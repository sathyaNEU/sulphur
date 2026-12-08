#!/usr/bin/env python3
"""task22 architecture 4: the core, proved on the world's own arrays before any pack exists.

A rural electric cooperative in southeastern Arizona (every clock on Mountain Standard Time the year round), twelve
distribution circuits out of six substations, the reporting year October 2025 to September 2026. A circuit goes on the 2027 worst-performing-circuit program when its SAIDI for the year, outside
declared storm restoration, is over 300 minutes: customer-minutes of interruption from the loss of supply to the
restoration of each service, over the services normally fed from the circuit. The outage system's own ledger does
not hold that figure. The index adds over the three kinds of device that open, and each kind is one independent
step on its own records, none using another's result:

  step 1 (demanding)  breaker lockouts: who the breaker was feeding at the time (a sister circuit rides the same
                      breaker while its own is out for station work) and each section's own restoration time, both
                      replayed from the switching log; the ledger holds one count from the as-built model and one end
  step 2 (hard, S1)   recloser bank lockouts: a bank is three single-phase units and a lockout opens the faulted
                      phase's unit; the ledger counts every service behind the bank and the map holds no phase. Which
                      laterals share a phase, and which phases each lockout opened, are read from who called together
                      over seven years, the calls a lateral makes when it is out against the stray calls it makes
                      when it is not
  step 3 (hard, S2)   fuse and transformer outages: the ledger starts each one at its first call. How long the
                      services had been dark is the wait for the first of the households behind the device to call,
                      on the clock they live by: the calling hazard by hour is fitted from the later calls of the
                      same events, jointly with the share of it left once the outage is confirmed and the recorded
                      message goes up, and each start is then the posterior over when the fault fell

The circuit's SAIDI (the combine) is graded only as the call. Nothing here reads a prompt or solves a task: it
simulates the process that writes the files and runs named estimators on what the files will hold. Standard library
and numpy only. It ends on corelib.run(spec) and then audit(), the architect's reading of the v6 audit's Part D:
every rival of a hard step is laid on that step's own record, a rival the record cannot reject joins the band before
any route is priced, and a simple rival that survives and files the golden's call makes the step a catch.
--detail prints the tables the design note and the build brief quote.
"""
import datetime as dt
import itertools
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".claude", "skills", "stumping"))
import corelib  # noqa: E402

SEED = 22401
LINE = 300.0                                 # minutes a year (the board's reliability policy, after RUS 1730A-119)
STREAMS = ("net", "house", "weather", "faults", "calls", "crew", "stray", "ties")
RNG = {k: np.random.default_rng([SEED, i]) for i, k in enumerate(STREAMS)}

# ------------------------------------------------------------------------------------------------ calendar
D0, D1 = dt.date(2019, 10, 1), dt.date(2026, 10, 1)            # the outage system's archive
NDAY = (D1 - D0).days
NH = NDAY * 24
RY0 = (dt.date(2025, 10, 1) - D0).days * 1440.0               # the reporting year starts here (minutes)
Y5 = (dt.date(2021, 10, 1) - D0).days * 1440.0                # the last five years, for the shorter-record variants
_dates = [D0 + dt.timedelta(days=i) for i in range(NDAY)]
DAY_WKEND = np.array([d.weekday() >= 5 for d in _dates])
DAY_MONTH = np.array([d.month for d in _dates])
HOD = np.tile(np.arange(24), NDAY)
HWK = np.repeat(DAY_WKEND, 24)
HGRID = np.arange(NH + 1) * 60.0
YEARS = NDAY / 365.25

# the world's calling hazard: calls an hour from one household that is dark and has not called, before the outage
# is confirmed, by clock hour, weekday and weekend. Nothing downstream of the simulation reads these.
H_WKDAY = np.array([.012, .012, .012, .012, .012, .05, .30, .45, .30, .12, .12, .12, .12, .12, .12, .12, .25, .50, .50,
                    .50, .50, .35, .15, .04])
H_WKEND = np.array([.012, .012, .012, .012, .012, .03, .12, .30, .40, .30, .30, .30, .30, .30, .30, .30, .35, .50, .50,
                    .50, .50, .35, .15, .04])
DELTA = 0.35                                 # the share of the hazard left once the recorded message is up
H0_CUM = np.concatenate([[0.0], np.cumsum(np.where(HWK, H_WKEND[HOD], H_WKDAY[HOD]))])


def Hc(t, cum=H0_CUM):
    return np.interp(t, HGRID, cum)


def Hinv(v, cum=H0_CUM):
    return np.interp(v, cum, HGRID)


# ------------------------------------------------------------------------------------------------ network
# circuit: name, services, median lateral, mean services a transformer, service share by zone (zone 0 sits behind
# the breaker only, zone k behind recloser bank k), breaker lockouts a year, lockouts a year per bank, and the
# circuit's exposure (trees, age, miles of line a service) as a multiple of the system's fuse and transformer rates
CIRC = [
    ("Ash Creek 1",     1460, 12.0, 2.2, (0.50, 0.30, 0.20),       0.55, 2.2, 1.0),
    ("Ash Creek 2",     1120,  9.0, 1.6, (0.40, 0.35, 0.25),       0.60, 2.4, 1.0),
    ("Cienega 1",        980,  8.0, 1.5, (0.35, 0.30, 0.20, 0.15), 0.60, 2.0, 1.0),
    ("Cienega 2",       1240, 10.0, 1.8, (0.45, 0.30, 0.25),       0.65, 2.2, 1.0),
    ("Mesquite Flat 1", 1380, 13.0, 2.4, (0.45, 0.30, 0.25),       0.50, 2.2, 0.9),
    ("Mesquite Flat 2",  860,  7.0, 1.4, (0.45, 0.30, 0.25),       0.60, 2.2, 1.4),
    ("Pinnacle 1",      1180,  9.0, 1.6, (0.30, 0.30, 0.25, 0.15), 0.55, 2.0, 1.0),
    ("Pinnacle 2",       940,  8.0, 1.5, (0.40, 0.35, 0.25),       0.65, 2.4, 1.0),
    ("Sand Tank 1",     1320, 11.0, 2.0, (0.50, 0.30, 0.20),       0.60, 2.2, 1.0),
    ("Sand Tank 2",     1040,  8.0, 1.5, (0.45, 0.30, 0.25),       0.55, 2.4, 1.0),
    ("Turkey Creek 1",  1210, 10.0, 1.8, (0.50, 0.25, 0.25),       0.60, 2.2, 1.0),
    ("Turkey Creek 2",   780,  7.0, 1.4, (0.70, 0.18, 0.12),       0.35, 1.6, 2.6),
]
NAMES = [c[0] for c in CIRC]
NC = len(CIRC)
SISTER = [c + 1 if c % 2 == 0 else c - 1 for c in range(NC)]    # two circuits a substation
F_LAT, F_TX = 0.45, 0.10                     # fuse and transformer faults a year, per lateral and per transformer

rng = RNG["net"]
LAT_C, LAT_Z, LAT_P, LAT_N, TX_L, TX_N = [], [], [], [], [], []
for ci, (name, n, med, tmean, zones, s_rate, r_rate, f_mult) in enumerate(CIRC):
    shares = rng.dirichlet([3.0, 3.0, 3.0])                     # the phases never carry equal numbers of services
    left = n
    while left > 0:
        size = min(int(np.clip(round(rng.lognormal(np.log(med), 0.6)), 2, 120)), left)
        if left - size == 1:
            size += 1
        LAT_C.append(ci)
        LAT_Z.append(int(rng.choice(len(zones), p=zones)))
        LAT_P.append(int(rng.choice(3, p=shares)))
        LAT_N.append(size)
        rem = size
        while rem > 0:
            t = min(rem, 1 + int(rng.poisson(tmean - 1.0)))
            TX_L.append(len(LAT_C) - 1)
            TX_N.append(t)
            rem -= t
        left -= size
LAT_C, LAT_Z, LAT_P, LAT_N, TX_L, TX_N = (np.array(x) for x in (LAT_C, LAT_Z, LAT_P, LAT_N, TX_L, TX_N))
NL, NT = len(LAT_C), len(TX_L)
H_TX = np.repeat(np.arange(NT), TX_N)                           # one household a service
H_LAT = TX_L[H_TX]
H_C = LAT_C[H_LAT]
NHH = len(H_TX)
FRAIL = RNG["house"].gamma(6.0, 1.0 / 6.0, NHH)                 # a household's own readiness to call, mean 1
NCUST = np.array([int((H_C == c).sum()) for c in range(NC)])
LAT_HH = [np.flatnonzero(H_LAT == l) for l in range(NL)]
TX_HH = [np.flatnonzero(H_TX == t) for t in range(NT)]
CIRC_HH = [np.flatnonzero(H_C == c) for c in range(NC)]

# station work: once a year each circuit's breaker is out for some weeks and the circuit rides its sister's breaker
rng = RNG["ties"]
TIED = [[] for _ in range(NC)]                                  # per circuit: (from, to) minutes fed by the sister
for y in range(int(YEARS)):
    for c in range(NC):
        a = (y * 365 + float(rng.uniform(20, 330))) * 1440.0
        b = a + float(rng.lognormal(np.log(18.0), 0.5)) * 1440.0
        if not any(a < q and p < b for p, q in TIED[SISTER[c]]):
            TIED[c].append((a, b))


def breaker_of(c, t):
    """The circuit whose breaker feeds circuit c at minute t."""
    return SISTER[c] if any(a <= t < b for a, b in TIED[c]) else c


# ------------------------------------------------------------------------------------------------ fault times
rng = RNG["weather"]
DIURNAL = np.array([.7, .7, .7, .7, .7, .8, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.1, 1.5, 1.5, 1.5, 1.5, 1.5, 1.3,
                    1.0, .9, .8])
SEASON = np.array([0, .8, .8, .9, 1.0, 1.2, 1.4, 1.5, 1.4, 1.0, .9, .9, .8])      # by month
DAYX = rng.gamma(0.6, 1.0 / 0.6, NDAY)                           # the day's weather: a few days carry many faults
STORM = DAYX >= np.quantile(DAYX, 0.985)                         # worked under declared storm restoration: excluded
WT = DIURNAL[HOD] * np.repeat(SEASON[DAY_MONTH] * DAYX * (~STORM), 24)
WCUM = np.cumsum(WT / WT.sum())


def fault_times(k, rng):
    h = np.searchsorted(WCUM, rng.uniform(0, 1, k))
    return (h + rng.uniform(0, 1, k)) * 60.0


def night(t):
    h = (t / 60.0) % 24
    return (h >= 22) | (h < 6)


EV = []                                      # every sustained interruption outside declared storm restoration
rng = RNG["faults"]
crew = RNG["crew"]
for ci, (name, n, med, tmean, zones, s_rate, r_rate, f_mult) in enumerate(CIRC):
    lats = np.flatnonzero(LAT_C == ci)
    for s in fault_times(rng.poisson(s_rate * YEARS), rng):      # a fault between the breaker and the first bank
        EV.append({"cls": "S", "fault_c": ci, "onset": float(s), "tie": bool(rng.uniform() < 0.8),
                   "t1": float(rng.uniform(20, 45)), "t_tie": float(rng.uniform(45, 80)),
                   "t_all": float(max(crew.lognormal(np.log(110.0), 0.4) + (35.0 if night(s) else 0.0), 100.0))})
    for b in range(1, len(zones)):
        down = lats[LAT_Z[lats] >= b]
        share = np.array([LAT_N[down][LAT_P[down] == p].sum() for p in range(3)], float)
        share = share / share.sum()
        for s in fault_times(rng.poisson(r_rate * YEARS), rng):
            u = rng.uniform()
            pw = (0.5 / 3 + 0.5 * share) * (share > 0)
            if u < 0.88:
                ph = [int(rng.choice(3, p=pw / pw.sum()))]
            elif u < 0.96:
                ph = sorted(rng.choice(3, 2, replace=False).tolist())
                if share[ph].sum() == 0:
                    ph = [int(np.argmax(share))]
            else:
                ph = [0, 1, 2]
            EV.append({"cls": "R", "c": ci, "bank": b, "onset": float(s), "phases": ph})
    for l in lats:
        for s in fault_times(rng.poisson(f_mult * F_LAT * (LAT_N[l] / med) ** 0.5 * YEARS), rng):
            EV.append({"cls": "F", "c": ci, "dev": "fuse", "lat": int(l), "onset": float(s)})
    for t in np.flatnonzero(LAT_C[TX_L] == ci):
        for s in fault_times(rng.poisson(f_mult * F_TX * YEARS), rng):
            EV.append({"cls": "F", "c": ci, "dev": "tx", "tx": int(t), "onset": float(s)})
EV.sort(key=lambda e: e["onset"])
MOMENT = fault_times(rng.poisson(9.0 * NC * YEARS), rng)         # breaker operations that reclosed and held (SCADA)

# ------------------------------------------------------------------------------------------------ calls, the ledger
rng = RNG["calls"]
stray = RNG["stray"]
CALLS = []                                   # (event, household, minute)
for i, e in enumerate(EV):
    if e["cls"] == "S":
        brk = breaker_of(e["fault_c"], e["onset"])
        on = [c for c in (brk, SISTER[brk]) if breaker_of(c, e["onset"]) == brk]
        hh = np.concatenate([CIRC_HH[c] for c in on])
        z, home = LAT_Z[H_LAT[hh]], H_C[hh]
        rest = np.where(home != e["fault_c"], e["t1"],
                        np.where((z >= 1) & e["tie"], e["t_tie"], e["t_all"])) + e["onset"]
        e.update(c=brk, on=on)
        dur = None
    elif e["cls"] == "R":
        lats = np.flatnonzero((LAT_C == e["c"]) & (LAT_Z >= e["bank"]) & np.isin(LAT_P, e["phases"]))
        hh = np.concatenate([LAT_HH[l] for l in lats])
        dur = 75.0
    else:
        hh = LAT_HH[e["lat"]] if e["dev"] == "fuse" else TX_HH[e["tx"]]
        dur = 95.0
    n = len(hh)
    start = e["onset"] + rng.uniform(1.0, 3.5, n)                 # the minutes a household takes to reach the phone
    c = rng.exponential(1.0, n) / FRAIL[hh]                      # its threshold on the clock's hazard
    t_un = Hinv(Hc(start) + c)
    if e["cls"] == "S":
        created = e["onset"]                                     # SCADA times the trip
        conf = created + float(rng.uniform(1.0, 2.5))
    else:
        created = float(t_un.min())                              # the first call opens the outage
        conf = created + float(rng.lognormal(np.log(14.0), 0.5))
        e["dur"] = float(crew.lognormal(np.log(dur), 0.45) + (35.0 if night(created) else 0.0))
        rest = np.full(n, created + e["dur"])
    spent = Hc(np.maximum(conf, start)) - Hc(start)              # hazard spent before the recorded message went up
    t_call = np.where(t_un <= conf, t_un, Hinv(Hc(np.maximum(conf, start)) + (c - spent) / DELTA))
    ok = t_call < rest
    e.update(created=created, conf=conf, restored=float(rest.max()), n_out=n, hh=hh, rest=rest)
    CALLS += [(i, int(h), float(t)) for h, t in zip(hh[ok], t_call[ok])]
    if e["cls"] == "R":                      # a few calls from services that were not out, grouped into the event
        behind = (H_C == e["c"]) & (LAT_Z[H_LAT] >= e["bank"])
        e["n_model"] = int(behind.sum())     # what the ledger counts: every service behind the bank
        scope = np.flatnonzero(behind & ~np.isin(LAT_P[H_LAT], e["phases"]))
        k = min(int(stray.poisson(0.5)), len(scope))
        for h in (stray.choice(scope, k, replace=False) if k else []):
            CALLS.append((i, int(h), float(stray.uniform(created + 1.0, e["restored"]))))
CALLS.sort(key=lambda r: (r[0], r[2]))
C_EV, C_HH, C_T = (np.array([r[k] for r in CALLS]) for k in range(3))
EV_CALLS = {}
for k, i in enumerate(C_EV):
    EV_CALLS.setdefault(int(i), []).append(k)
IN_RY = np.array([e["created"] >= RY0 for e in EV])
# The policy leaves out an interruption whose ticket was opened on a declared major event day. No fault here falls on
# one, but a first call can come after midnight into one: those tickets are out of the index and out of every fit.
MED_OPEN = np.array([bool(STORM[min(int(e["created"] // 1440), NDAY - 1)]) for e in EV])
S_IDX = [i for i, e in enumerate(EV) if e["cls"] == "S" and not MED_OPEN[i]]
R_IDX = [i for i, e in enumerate(EV) if e["cls"] == "R" and not MED_OPEN[i]]
F_IDX = [i for i, e in enumerate(EV) if e["cls"] == "F" and not MED_OPEN[i]]
R_RY = [i for i in R_IDX if IN_RY[i]]
F_RY = [i for i in F_IDX if IN_RY[i]]


def by_circuit(events, value):
    out = np.zeros(NC)
    for i in events:
        out[EV[i]["c"]] += value(i)
    return out


# ------------------------------------------------------------------------------------------------ step 1
# breaker lockouts: the services the breaker fed at the time, each to its own restoration, by home circuit
S_TRUE = np.zeros(NC)
S_FACE = np.zeros(NC)                         # the ledger: the as-built count, one end
for i in S_IDX:
    e = EV[i]
    if not IN_RY[i]:
        continue
    np.add.at(S_TRUE, H_C[e["hh"]], e["rest"] - e["onset"])
    S_FACE[e["c"]] += NCUST[e["c"]] * e["t_all"]
S_GOLD = S_TRUE.copy()                        # the switching log holds every operation and its minute
S_LAG = float(np.median([C_T[EV_CALLS[i]].min() - EV[i]["onset"] for i in S_IDX if i in EV_CALLS]))

# ------------------------------------------------------------------------------------------------ step 2
SUBSETS = [s for k in (1, 2, 3) for s in itertools.combinations(range(3), k)]
SUB_HAS = np.array([[p in s for p in range(3)] for s in SUBSETS], float)
SUB_SIZE = np.array([len(s) for s in SUBSETS])
LOGFACT = np.cumsum(np.concatenate([[0.0], np.log(np.arange(1, 600))]))


def lpois(y, mu):
    mu = np.maximum(mu, 1e-9)
    return y * np.log(mu) - mu - LOGFACT[np.minimum(y, 599)]


def bank_record(ci, t_from=0.0, binary=False):
    """One circuit's bank lockouts as the files hold them: calls by lateral, and which laterals sit behind the bank."""
    lats = np.flatnonzero((LAT_C == ci) & (LAT_Z >= 1))
    pos = {int(l): k for k, l in enumerate(lats)}
    evs = [i for i in R_IDX if EV[i]["c"] == ci and EV[i]["created"] >= t_from]
    Y = np.zeros((len(evs), len(lats)), int)
    S = np.zeros((len(evs), len(lats)), bool)
    for k, i in enumerate(evs):
        S[k] = LAT_Z[lats] >= EV[i]["bank"]
        for r in EV_CALLS.get(i, []):
            Y[k, pos[int(H_LAT[C_HH[r]])]] += 1
    return lats, evs, (np.minimum(Y, 1) if binary else Y), S


def fit_phases(ci, eps=0.002, restarts=16, seed=0, t_from=0.0, binary=False, soft=True, prior0=(0.8, 0.12, 0.08),
               mode="mean", well=10):
    """Each lateral behind a bank sits on one of three phases and each lockout opened one, two or three of the
    bank's units. Both are read from who called together over the whole record: laterals to classes, each event to
    the classes that were out, the calls a lateral makes when it is out set against the stray calls it makes when
    it is not. The share of lockouts that opened more than one unit is counted where the calls leave no doubt.
    Returns the customers interrupted, event by event."""
    lats, evs, Y, S = bank_record(ci, t_from, binary)
    n = LAT_N[lats].astype(float)
    E, L = Y.shape
    Sf = S.astype(float)
    rng = np.random.default_rng([SEED, 700 + ci, seed])
    LPout = lpois(Y, n[None, :] * eps) * Sf
    lp0 = np.log(np.array(prior0)[SUB_SIZE - 1] / np.where(SUB_SIZE < 3, 3.0, 1.0))

    def e_step(z, lp):
        inn = Sf[:, None, :] * SUB_HAS[:, z][None, :, :]
        q = np.maximum((Y[:, None, :] * inn).sum(2) / np.maximum((n[None, None, :] * inn).sum(2), 1.0), 1e-4)
        LPin = lpois(Y[:, None, :], n[None, None, :] * q[:, :, None]) * Sf[:, None, :]
        ll = (LPin * inn).sum(2) + (LPout[:, None, :] * (1.0 - SUB_HAS[:, z][None, :, :])).sum(2) + lp[None, :]
        m = ll.max(1, keepdims=True)
        W = np.exp(ll - m)
        return float((m[:, 0] + np.log(W.sum(1))).sum()), W / W.sum(1, keepdims=True), LPin

    best = None
    for r in range(restarts):
        z = rng.integers(0, 3, L)
        if r % 2 == 0:                          # seed the classes from the events with the most calling laterals
            order = np.argsort(-(Y > 0).sum(1) + rng.uniform(0, 3.0, E) * (r > 0))
            used = np.zeros(L, bool)
            k = 0
            for e in order:
                c = (Y[e] > 0) & ~used
                if c.sum() >= 2 and k < 3:
                    z[c] = k
                    used |= c
                    k += 1
        old = -np.inf
        for _ in range(80):
            obj, W, LPin = e_step(z, lp0)
            post = np.zeros((L, 3))
            for p in range(3):
                post[:, p] = np.einsum("ej,ejl->l", W * SUB_HAS[:, p][None, :], LPin) + np.einsum(
                    "e,el->l", (W * (1.0 - SUB_HAS[:, p])[None, :]).sum(1), LPout)
            z = post.argmax(1)
            if abs(obj - old) < 1e-7:
                break
            old = obj
        if best is None or obj > best[0]:
            pr = np.exp(post - post.max(1, keepdims=True))
            best = (obj, z.copy(), pr / pr.sum(1, keepdims=True))
    obj, z, pr = best
    _, W, _ = e_step(z, lp0)
    clear = Y.sum(1) >= well
    size = np.array([(SUB_SIZE[W[clear].argmax(1)] == k).sum() for k in (1, 2, 3)], float) if clear.any() else np.zeros(3)
    prior = (size + np.array(prior0) * 3.0) / (size.sum() + 3.0)
    _, W, _ = e_step(z, np.log(prior[SUB_SIZE - 1] / np.where(SUB_SIZE < 3, 3.0, 1.0)))
    memb = (pr if soft else np.eye(3)[z]) @ SUB_HAS.T                              # lateral inside each out-set
    size = (Sf[:, :, None] * n[None, :, None] * memb[None, :, :]).sum(1)          # services out under each out-set
    out = {}
    for k, i in enumerate(evs):
        out[i] = float(size[k, int(W[k].argmax())]) if mode == "map" else float((W[k] * size[k]).sum())
    return out, {"z": z, "W": W, "lats": lats, "evs": evs, "Y": Y, "S": S, "prior": prior, "sizes": size}


def phases(**kw):
    out, info = {}, {}
    for ci in range(NC):
        o, f = fit_phases(ci, **kw)
        out.update(o)
        info[ci] = f
    return out, info


P_VARIANTS = [("golden", {}), ("most likely out-set", {"mode": "map"}), ("stray rate halved", {"eps": 0.001}),
              ("stray rate 0.005", {"eps": 0.005}), ("even prior on units", {"prior0": (1 / 3.0, 1 / 3.0, 1 / 3.0)}),
              ("called or not", {"binary": True}), ("each lateral to one class", {"soft": False}),
              ("clear at 6 calls", {"well": 6}), ("last five years", {"t_from": Y5}), ("other starts", {"seed": 1})]
P_FIT = {name: phases(**kw) for name, kw in P_VARIANTS}
P_CI = {name: v[0] for name, v in P_FIT.items()}
P_INFO = P_FIT["golden"][1]

# the rivals of step 2, each a figure a run could file for the customers interrupted
P_RIV = {"face": {}, "third": {}, "callers": {}, "grossup": {}}
for ci in range(NC):
    f = P_INFO[ci]
    n = LAT_N[f["lats"]].astype(float)
    for k, i in enumerate(f["evs"]):
        e = EV[i]
        c = f["Y"][k] > 0
        P_RIV["face"][i] = float(e["n_model"])                  # the ledger's count
        P_RIV["third"][i] = e["n_model"] / 3.0                  # one unit in three
        P_RIV["callers"][i] = float(n[c].sum())                 # the laterals a call came from
        q = max(f["Y"][k][c].sum() / n[c].sum(), 1e-3)          # the event's calling rate, zero-truncated, and each
        for _ in range(60):                                     # calling lateral over its chance of having called
            q = max(f["Y"][k][c].sum() / (n[c] / (1.0 - np.exp(-n[c] * q))).sum(), 1e-4)
        P_RIV["grossup"][i] = float(min((n[c] / (1.0 - np.exp(-n[c] * q))).sum(), e["n_model"]))
# and the calibrated rivals: how many were out from how many called. On a fuse outage every service behind the fuse is
# out, so the share of them that call (after the first call, which is what opened the ticket) is read there, flat or
# by the clock block the ticket opened in, and a bank lockout's calls are divided by it
_FUSE = [i for i, e in enumerate(EV) if e["cls"] == "F" and e["dev"] == "fuse" and e["n_out"] >= 5 and not MED_OPEN[i]]
_CLK = ((0, 5), (5, 8), (8, 17), (17, 24))


def _blk(i):
    h = (EV[i]["created"] / 60.0) % 24
    return next(k for k, (lo, hi) in enumerate(_CLK) if lo <= h < hi)


def _ncalls(i):
    return len(EV_CALLS.get(i, []))


SHARE_FLAT = sum(_ncalls(i) - 1 for i in _FUSE) / float(sum(EV[i]["n_out"] - 1 for i in _FUSE))
SHARE_BLK = [sum(_ncalls(i) - 1 for i in _FUSE if _blk(i) == k) / float(max(sum(EV[i]["n_out"] - 1 for i in _FUSE
             if _blk(i) == k), 1)) for k in range(4)]
P_RIV.update({"calls over share": {}, "calls over share by block": {}, "calls floored": {}, "calls to thirds": {}})
for i in R_IDX:
    m = float(EV[i]["n_model"])
    raw = _ncalls(i) / max(SHARE_BLK[_blk(i)], 1e-3)
    P_RIV["calls over share"][i] = float(min(max(_ncalls(i) / SHARE_FLAT, 1.0), m))
    P_RIV["calls over share by block"][i] = float(min(max(raw, 1.0), m))
    P_RIV["calls floored"][i] = float(min(max(raw, P_RIV["callers"][i]), m))        # never under the laterals that called
    P_RIV["calls to thirds"][i] = float(min((m / 3.0, 2.0 * m / 3.0, m), key=lambda v: abs(v - raw)))   # units from volume
P_ALL = dict(P_CI, **P_RIV)
P_TRUE = {i: float(EV[i]["n_out"]) for i in R_IDX}

# ------------------------------------------------------------------------------------------------ step 3


def bins_hourly(split=True, pool_night=True):
    b = np.zeros((24, 2), int)
    k = 0
    for wk in (0, 1):
        for h in range(24):
            if pool_night and h < 5:
                continue
            if wk == 1 and not split:
                b[h, wk] = b[h, 0]
            else:
                k += 1
                b[h, wk] = k
    return b


def bins_block(width=3):
    return np.array([[h // width, h // width + 24 // width] for h in range(24)])


def bin_tables(btab):
    hb = btab[HOD, HWK.astype(int)]
    nb = int(btab.max()) + 1
    cum = np.zeros((nb, NH + 1))
    for b in range(nb):
        cum[b, 1:] = np.cumsum((hb == b) * 60.0)
    return hb, nb, cum


def bin_time(t, hb, nb, cum):
    f = np.clip(t / 60.0, 0, NH - 1e-9)
    i = f.astype(int)
    out = cum[:, i].T.copy()
    out[np.arange(len(t)), hb[i]] += (f - i) * 60.0
    return out


def exposure(events, btab, whole=False):
    """Calls after an event's first, and the household-minutes at risk of one, by clock bin, before and after the
    confirmation. whole: every household from the SCADA trip (the breaker lockouts, where the start is known)."""
    hb, nb, cum = bin_tables(btab)
    calls, expo = np.zeros((nb, 2)), np.zeros((nb, 2))
    seg = ([], [], [], [])
    for i in events:
        e = EV[i]
        t = C_T[EV_CALLS.get(i, [])] if i in EV_CALLS else np.zeros(0)
        if whole:
            who = C_HH[EV_CALLS.get(i, [])] if i in EV_CALLS else np.zeros(0, int)
            end = e["rest"].copy()
            pos = {int(h): k for k, h in enumerate(e["hh"])}
            for h, tt in zip(who, t):
                end[pos[int(h)]] = tt
            later, a0 = t, e["onset"]
        else:
            if e["n_out"] < 2:
                continue
            later = np.delete(t, int(np.argmin(t)))
            end = np.concatenate([later, np.full(e["n_out"] - 1 - len(later), e["restored"])])
            a0 = e["created"]
        conf = min(e["conf"], e["restored"])
        seg[0].append(np.full(len(end), a0))
        seg[1].append(np.minimum(end, conf))
        seg[2].append(np.full(len(end), conf))
        seg[3].append(np.maximum(end, conf))
        for tt in later:
            calls[hb[int(tt // 60)], 0 if tt <= conf else 1] += 1
    for k in (0, 1):
        a, b = np.concatenate(seg[2 * k]), np.concatenate(seg[2 * k + 1])
        expo[:, k] = (bin_time(b, hb, nb, cum) - bin_time(a, hb, nb, cum)).sum(0)
    return calls, expo, hb


def fit_hazard(events, btab, joint=True, delta=None, whole=False):
    """Calls an hour from one dark household by clock bin before the confirmation, and the share left after it."""
    calls, expo, hb = exposure(events, btab, whole)
    if not joint:                               # two stages: the minutes before the confirmation, then the share left
        h = calls[:, 0] / np.maximum(expo[:, 0], 1e-9)
        return h * 60.0, calls[:, 1].sum() / max((h * expo[:, 1]).sum(), 1e-9), hb, calls, expo
    d = 0.5 if delta is None else delta
    for _ in range(300):
        h = calls.sum(1) / np.maximum(expo[:, 0] + d * expo[:, 1], 1e-9)
        if delta is None:
            d = calls[:, 1].sum() / max((h * expo[:, 1]).sum(), 1e-9)
    return h * 60.0, d, hb, calls, expo


def fault_clock(kind="smooth"):
    """When faults fall on the clock: the breaker operations SCADA timed, by hour."""
    if kind == "flat":
        return np.ones(24)
    cnt = np.bincount(((MOMENT / 60.0) % 24).astype(int), minlength=24).astype(float)
    if kind == "smooth":
        cnt = (np.roll(cnt, 1) + cnt + np.roll(cnt, -1)) / 3.0
    return cnt / cnt.mean()


def lag_posterior(events, n_of, h_bin, hb, prior, react, step=5.0, horizon=36 * 60.0, spread=None):
    """Expected minutes from the loss of supply to the first call, event by event: the posterior over when the fault
    fell, given that none of the n households behind the device called before the first one did. spread: households
    differ in readiness to call (a gamma spread of that shape on the hazard), so the first of n is the readiest."""
    cum = np.concatenate([[0.0], np.cumsum(h_bin[hb])])
    k = np.arange(0, int(horizon / step) + 1) * step
    out = {}
    for i in events:
        t1 = EV[i]["created"] - react
        s = t1 - k
        s = s[s >= 0]
        Hs = np.interp(s, HGRID, cum)
        if spread is None:
            wgt = prior[((s / 60.0) % 24).astype(int)] * np.exp(-n_of[i] * (Hs[0] - Hs))
        else:
            wgt = prior[((s / 60.0) % 24).astype(int)] * np.exp(-(spread * n_of[i] + 1.0) * np.log1p((Hs[0] - Hs) / spread))
        out[i] = react + float((k[:len(s)] * wgt).sum() / wgt.sum())
    return out


def fit_spread(model):
    """How far households differ in readiness to call: the shape of a gamma spread on the hazard, by likelihood on the
    breaker lockouts, where SCADA times the start and every household's hours at risk are known."""
    cum = np.concatenate([[0.0], np.cumsum(model["h"][model["hb"]])])
    A, called = [], []
    for i in S_IDX:
        e = EV[i]
        end, got = e["rest"].copy(), np.zeros(len(e["rest"]), bool)
        pos = {int(h): j for j, h in enumerate(e["hh"])}
        for r in EV_CALLS.get(i, []):
            end[pos[int(C_HH[r])]], got[pos[int(C_HH[r])]] = C_T[r], True
        a0 = e["onset"] + model["react"]
        end = np.maximum(end, a0)
        c = np.clip(e["conf"], a0, None)
        A.append(np.interp(np.minimum(end, c), HGRID, cum) - np.interp(a0, HGRID, cum)
                 + model["delta"] * (np.interp(np.maximum(end, c), HGRID, cum) - np.interp(c, HGRID, cum)))
        called.append(got)
    A, called = np.concatenate(A), np.concatenate(called)
    grid = (1.5, 2.0, 3.0, 4.0, 5.0, 6.0, 8.0, 10.0, 15.0, 25.0, 50.0, 1e6)
    ll = [float((-(k + called) * np.log1p(A / k)).sum()) for k in grid]
    return grid[int(np.argmax(ll))]


N_F = {i: float(EV[i]["n_out"]) for i in F_IDX}
B_VARIANTS = [
    ("golden", {}), ("hazard and share left in two stages", {"joint": False}), ("faults flat on the clock", {"clock": "flat"}),
    ("fault clock unsmoothed", {"clock": "hourly"}), ("three-hour blocks", {"btab": bins_block(3)}),
    ("two-hour blocks", {"btab": bins_block(2)}),
    ("weekday and weekend together", {"btab": bins_hourly(split=False)}),
    ("small hours hour by hour", {"btab": bins_hourly(pool_night=False)}), ("no minutes to the phone", {"react": 0.0}),
    ("look back two days", {"horizon": 48 * 60.0}), ("last five years", {"t_from": Y5}),
    ("households differ in readiness", {"spread": "fit"}),
    ("mean wait by size, forward", {"forward": True}),
]


def b_model(btab=None, joint=True, clock="smooth", react=None, horizon=36 * 60.0, t_from=0.0, t_to=None, delta=None,
            events=None, whole=False, spread=None, forward=False):
    btab = bins_hourly() if btab is None else btab
    ev = [i for i in (F_IDX if events is None else events)
          if EV[i]["created"] >= t_from and (t_to is None or EV[i]["created"] < t_to)]
    h, d, hb, calls, expo = fit_hazard(ev, btab, joint, delta, whole)
    if whole or t_from > 0.0 or t_to is not None:   # the fuse and transformer events' own later calls on this model's bins
        fcalls, fexpo, _ = exposure(F_IDX, btab)
    else:
        fcalls, fexpo = calls, expo
    m = {"h": h, "delta": d, "hb": hb, "btab": btab, "prior": fault_clock(clock), "fcalls": fcalls, "fexpo": fexpo,
         "react": S_LAG if react is None else react, "horizon": horizon, "calls": calls, "expo": expo, "spread": None,
         "forward": forward, "fwd": {}}
    if spread == "fit":
        m["spread"] = fit_spread(m)
    return m


_FWD_STARTS = MOMENT[MOMENT < HGRID[-1] - 80 * 60.0]


def forward_wait(model, n):
    """The mean minutes from a fault to the first of n households calling, forward from every fault SCADA timed: the
    same fitted calling as the golden's, each outage given the mean wait of its size and not read on its own first
    call."""
    key = round(float(n), 3)
    if key not in model["fwd"]:
        cum = np.concatenate([[0.0], np.cumsum(model["h"][model["hb"]])])
        a = _FWD_STARTS + model["react"]
        k = np.arange(0, 72 * 12 + 1) * 5.0
        t = np.minimum(a[:, None] + k[None, :], HGRID[-1])
        surv = np.exp(-key * (np.interp(t, HGRID, cum) - np.interp(a, HGRID, cum)[:, None]))
        model["fwd"][key] = float(model["react"] + (surv.sum(1) * 5.0 - 2.5).mean())
    return model["fwd"][key]


def b_lag(model, events, n_of):
    if model.get("forward"):
        return {i: forward_wait(model, n_of[i]) for i in events}
    return lag_posterior(events, n_of, model["h"], model["hb"], model["prior"], model["react"], horizon=model["horizon"],
                         spread=model["spread"])


B_MODEL = {name: b_model(**kw) for name, kw in B_VARIANTS}
B_MODEL["nodefl"] = b_model(delta=1.0)                           # one hazard for every minute after the first call
B_MODEL["scal"] = b_model(events=S_IDX, whole=True, delta=1.0)   # the hazard read where SCADA timed the start
B_HELD = {"golden": b_model(t_to=RY0), "nodefl": b_model(t_to=RY0, delta=1.0), "scal": B_MODEL["scal"]}


def held_out_ratio(name):
    """The reporting year's later calls before the confirmation, fuse and transformer outages, over what a model of the
    calling fitted on the six years before gives for them."""
    m = B_HELD[name]
    c, x, _ = exposure(F_RY, m["btab"])
    return float(c[:, 0].sum() / max((m["h"] / 60.0 * x[:, 0]).sum(), 1e-9))
_c, _e = B_MODEL["golden"]["calls"], B_MODEL["golden"]["expo"]
H_CONST = float(_c[:, 0].sum() / _e[:, 0].sum())                 # calls a household-minute, no clock


def own_gap(i):
    t = np.sort(C_T[EV_CALLS[i]])
    return float(np.mean(np.diff(t))) if len(t) > 1 else 0.0


def cut_rule(window, hour):
    """A threshold in place of the fit: a first call inside the morning window is an outage from the evening before."""
    def lag(i, n):
        t = EV[i]["created"]
        h = (t / 60.0) % 24
        return float((h - hour) % 24) * 60.0 if window[0] <= h < window[1] else 0.0
    return lag


B_RULES = {"recorded": lambda i, n: 0.0, "scada": lambda i, n: S_LAG, "gaps": lambda i, n: own_gap(i),
           "const": lambda i, n: 1.0 / (max(n, 1.0) * H_CONST)}
def local_rule(cap_h):
    """One move short of the fit's last step: the wait for the first of n at the fitted calling rate of the hour the
    first call came in, as if that hour's rate had held all the way back, capped."""
    g = B_MODEL["golden"]

    def lag(i, n):
        rate = g["h"][g["hb"][int(EV[i]["created"] // 60)]] / 60.0
        return S_LAG + min(1.0 / (max(n, 1.0) * max(rate, 1e-9)), cap_h * 60.0)
    return lag


for _cap in (6, 12, 24, 36):
    B_RULES["rate at the call's hour, cap %dh" % _cap] = local_rule(_cap)
CUTS = {"cut 5-8 from 23": ((5, 8), 23), "cut 5-8 from 22": ((5, 8), 22), "cut 5-9 from 0": ((5, 9), 0),
        "cut 4-8 from 2": ((4, 8), 2), "cut 5-8 from 2": ((5, 8), 2), "cut 5-8 from 3": ((5, 8), 3),
        "cut 5-7 from 1": ((5, 7), 1), "cut 6-8 from 3": ((6, 8), 3)}
for _k, (_w, _h) in CUTS.items():
    B_RULES[_k] = cut_rule(_w, _h)
B_NAMES = list(B_MODEL) + list(B_RULES)


def lags(bname, events, n_of):
    if bname in B_MODEL:
        return b_lag(B_MODEL[bname], events, n_of)
    return {i: B_RULES[bname](i, n_of[i]) for i in events}


F_LAG = {b: lags(b, F_RY, N_F) for b in B_NAMES}
F_TRUE_LAG = {i: EV[i]["created"] - EV[i]["onset"] for i in F_IDX}

# ------------------------------------------------------------------------------------------------ the record tests
# Every rival of a hard step says something the files can be held against. Step 3's rivals each say when the services
# went dark, and three statistics stand against that: the later calls of the fuse and transformer events themselves,
# before and after the confirmation; the clock the first reports keep against the clock the faults keep (the breaker
# operations SCADA timed); and, where SCADA timed a lockout, how many small laterals had called inside 90 minutes.
# Step 2's rivals each say how many services a bank lockout took out, and three stand against that: the laterals that
# called twice or more were out; a unit opens a whole phase; and were every lateral out, the large ones would call.
BLOCKS = ((0, 5), (5, 8), (8, 17), (17, 24))
SMALL = [i for i in F_IDX if EV[i]["n_out"] <= 3]
SMALL_T = np.array([EV[i]["created"] for i in SMALL])
SMALL_N = np.array([EV[i]["n_out"] for i in SMALL], float)


def block_share(t):
    h = (np.asarray(t) / 60.0) % 24
    return np.array([float(((h >= a) & (h < b)).mean()) for a, b in BLOCKS])


CLOCK_OBS = block_share(SMALL_T)             # the clock the first reports of one to three services keep
CLOCK_FAULT = block_share(MOMENT)            # the clock the faults keep
_CLOCK = {}


def clock_pred(name, draws=60000):
    """The first-report clock a rival predicts for outages of one to three services: faults drawn on the SCADA clock,
    each waiting for the first of its households to call under the rival's model of the wait."""
    if name not in _CLOCK:
        if name in B_MODEL or name == "const":
            rng = np.random.default_rng([SEED, 900])
            s0 = rng.choice(MOMENT, draws)
            e = rng.exponential(1.0, draws) / rng.choice(SMALL_N, draws)
            if name == "const":
                t = s0 + S_LAG + e / H_CONST
            else:
                m = B_MODEL[name]
                cum = np.concatenate([[0.0], np.cumsum(m["h"][m["hb"]])])
                t = np.interp(np.interp(s0 + m["react"], HGRID, cum) + e, cum, HGRID)
            _CLOCK[name] = block_share(t)
        else:                                 # a start inside minutes of the fault: the reports keep the faults' clock
            _CLOCK[name] = CLOCK_FAULT
    return _CLOCK[name]


def small_group_share(name, minutes=90.0, lo=3, hi=10):
    """Where SCADA timed the loss of supply: the share of small laterals (3 to 10 services), dark for 90 minutes or
    more, that had called inside 90 minutes. Observed, and as a rival's model of the calling predicts it."""
    model = B_MODEL.get(name)
    cum = None if model is None else np.concatenate([[0.0], np.cumsum(model["h"][model["hb"]])])
    obs, pred = [], []
    for i in S_IDX:
        e = EV[i]
        who = set(H_LAT[C_HH[r]] for r in EV_CALLS.get(i, []) if C_T[r] <= e["onset"] + minutes)
        dark = e["rest"] - e["onset"] >= minutes
        for l in np.unique(H_LAT[e["hh"][dark]]):
            if lo <= LAT_N[l] <= hi:
                obs.append(1.0 if l in who else 0.0)
                if model is not None:
                    a, c, b = e["onset"] + model["react"], e["conf"], e["onset"] + minutes
                    H = (np.interp(c, HGRID, cum) - np.interp(a, HGRID, cum)) + model["delta"] * (
                        np.interp(b, HGRID, cum) - np.interp(c, HGRID, cum))
                    pred.append(1.0 - np.exp(-LAT_N[l] * max(H, 0.0)))
                elif name == "const":
                    pred.append(1.0 - np.exp(-LAT_N[l] * H_CONST * minutes))
                else:
                    pred.append(1.0)          # a start inside minutes of the fault: every small group has called
    return float(np.mean(obs)), float(np.mean(pred)), len(obs)


Z_LIM, GAP_LIM, RATIO_LIM = 4.0, 0.03, 0.20      # a rival is rejected on a miss of four standard errors that is also
                                                 # three points of share, or a fifth of a rate
PHASE_LIM, FIRM_LIM, PAIR_LIM = 0.18, 0.05, 0.20  # and on the share of lockouts its figure cannot be squared with
C48, X48, _ = exposure(F_IDX, np.array([[h, 24 + h] for h in range(24)]))   # later calls and exposure, hour by day type


def worst_hour(model):
    """Later calls before the confirmation, hour by hour of the clock, over what a model's rate gives: the worst hour."""
    rate = np.array([[model["h"][model["btab"][h, wk]] / 60.0 for wk in (0, 1)] for h in range(24)])
    exp = rate[:, 0] * X48[:24, 0] + rate[:, 1] * X48[24:, 0]
    obs = C48[:24, 0] + C48[24:, 0]
    z = np.where(exp >= 20.0, (obs - exp) / np.sqrt(np.maximum(exp, 1e-9)), 0.0)
    j = int(np.argmax(np.abs(z)))
    return j, float(obs[j] / max(exp[j], 1e-9)), float(z[j])


def b_tests(name):
    """A step 3 rival on the step's own record: rows of (statistic, the record, the rival, z, rejected)."""
    out = []
    model = B_MODEL.get(name)
    if model is not None:
        c, x, h = model["fcalls"], model["fexpo"], model["h"] / 60.0
        for k, what in ((0, "later calls before the confirmation, over what the rival's rate gives"),
                        (1, "later calls after the confirmation, over what the rival's rate gives")):
            exp = float((h * x[:, k]).sum() * (1.0 if k == 0 else model["delta"]))
            ratio = float(c[:, k].sum() / max(exp, 1e-9))
            z = (c[:, k].sum() - exp) / np.sqrt(max(exp, 1e-9))
            out.append((what, 1.0, ratio, z, abs(z) > Z_LIM and abs(ratio - 1.0) > RATIO_LIM))
        j, ratio, z = worst_hour(model)
        out.append(("later calls before the confirmation in the hour from %02d:00, over what the rival's rate gives" % j,
                    1.0, ratio, z, abs(z) > Z_LIM and abs(ratio - 1.0) > RATIO_LIM))
    if model is not None or name in ("const", "recorded", "scada"):
        pred, k = clock_pred(name), len(SMALL)
        z = (pred - CLOCK_OBS) / np.sqrt(CLOCK_OBS * (1 - CLOCK_OBS) / k)
        j = int(np.argmax(np.abs(z)))
        out.append(("first reports of one to three services, %02d:00 to %02d:00 (share)" % BLOCKS[j], float(CLOCK_OBS[j]),
                    float(pred[j]), float(z[j]), abs(z[j]) > Z_LIM and abs(pred[j] - CLOCK_OBS[j]) > GAP_LIM))
        o, p, k = small_group_share(name)
        z = (p - o) / np.sqrt(max(o * (1 - o), 1e-6) / k)
        out.append(("small laterals that had called inside 90 minutes of a SCADA-timed trip (share)", o, p, z,
                    abs(z) > Z_LIM and abs(p - o) > GAP_LIM))
    else:                                     # a rule that moves the start: the starts it implies, on the faults' clock
        imp = block_share(SMALL_T - np.array([B_RULES[name](i, N_F[i]) for i in SMALL]))
        z = (imp - CLOCK_FAULT) / np.sqrt(CLOCK_FAULT * (1 - CLOCK_FAULT) / len(SMALL))
        j = int(np.argmax(np.abs(z)))
        out.append(("starts the rule implies against the faults SCADA timed, %02d:00 to %02d:00 (share)" % BLOCKS[j],
                    float(CLOCK_FAULT[j]), float(imp[j]), float(z[j]),
                    abs(z[j]) > Z_LIM and abs(imp[j] - CLOCK_FAULT[j]) > GAP_LIM))
    return out


def p_tests(name):
    """A step 2 rival on the step's own record: rows of (statistic, the limit, the rival, z or None, rejected)."""
    low, n_ev, off, big_obs, big_exp, big_var = 0, 0, 0, 0.0, 0.0, 0.0
    for ci in range(NC):
        f = P_INFO[ci]
        n = LAT_N[f["lats"]].astype(float)
        for k, i in enumerate(f["evs"]):
            x = P_ALL[name].get(i)
            if x is None:                        # a rebuild on a shorter record says nothing of the earlier lockouts
                continue
            y = f["Y"][k]
            n_ev += 1
            low += x < float(n[y >= 2].sum()) - 0.5              # laterals with two calls or more were out
            off += np.min(np.abs(f["sizes"][k] - x)) > 0.10 * max(x, 1.0)   # a unit opens a whole phase
            if name == "face":                                   # were every lateral out, the large ones would call
                c = y > 0
                q = y[c].sum() / max(n[c].sum(), 1.0)
                bigl = f["S"][k] & (n >= 12)
                pz = np.exp(-n[bigl] * q)
                big_obs += float((y[bigl] == 0).sum())
                big_exp += float(pz.sum())
                big_var += float((pz * (1 - pz)).sum())
    same, differ = 0, 0                       # two lockouts of one bank with the same laterals calling: the same units
    for ci in range(NC):                      # opened, so the figure should be the same (nothing here uses the fit)
        f = P_INFO[ci]
        sets = [(i, EV[i]["bank"], set(np.flatnonzero(f["Y"][k] > 0))) for k, i in enumerate(f["evs"])
                if P_ALL[name].get(i) is not None]
        sets = [x for x in sets if len(x[2]) >= 4]
        for a in range(len(sets)):
            for b in range(a + 1, len(sets)):
                if sets[a][1] == sets[b][1] and len(sets[a][2] & sets[b][2]) >= 0.6 * len(sets[a][2] | sets[b][2]):
                    xa, xb = P_ALL[name][sets[a][0]], P_ALL[name][sets[b][0]]
                    same += 1
                    differ += abs(xa - xb) > 0.15 * max(xa, xb)
    out = [("pairs of lockouts with the same laterals calling whose figures differ by over 15 per cent (share of %d)" % same,
            PAIR_LIM, differ / max(same, 1), None, differ / max(same, 1) > PAIR_LIM),
           ("lockouts where the figure is under the laterals that called twice or more (share)", FIRM_LIM, low / n_ev,
            None, low / n_ev > FIRM_LIM),
           ("lockouts where the figure is no whole number of phases, over 10 per cent off (share)", PHASE_LIM, off / n_ev,
            None, off / n_ev > PHASE_LIM)]
    if name == "face":
        z = (big_obs - big_exp) / np.sqrt(max(big_var, 1e-9))
        out.append(("laterals of 12 services or more with no call, against what all-out predicts (count)", big_exp, big_obs,
                    z, z > Z_LIM))
    return out


def rejected_b(name):
    return any(t[4] for t in b_tests(name))


def rejected_p(name):
    return any(t[4] for t in p_tests(name))


# the battery: every rebuild of the golden's conventions a rigorous auditor would run, admitted when it stands on the
# step's own record and refused when the record rejects it
PN = [p for p, _ in P_VARIANTS if not rejected_p(p)]
BN = [b for b, _ in B_VARIANTS if not rejected_b(b)]
REFUSED = {"2": [p for p, _ in P_VARIANTS if p not in PN], "3": [b for b, _ in B_VARIANTS if b not in BN]}


# ------------------------------------------------------------------------------------------------ the combine
_RLAG = {}


def r_lag(pname, bname):
    if (pname, bname) not in _RLAG:
        _RLAG[(pname, bname)] = lags(bname, R_RY, {i: max(P_ALL[pname][i], 1.0) for i in R_RY})
    return _RLAG[(pname, bname)]


def figures_of(pname, bname):
    """The three steps' own figures by circuit under one setting of steps 2 and 3."""
    ci = by_circuit(R_RY, lambda i: P_ALL[pname][i])                               # customers interrupted, banks
    fcm = by_circuit(F_RY, lambda i: N_F[i] * (EV[i]["dur"] + F_LAG[bname][i]))    # customer-minutes, fuses and transformers
    return ci, fcm


def saidi(pname, bname, s_cm=None):
    rl = r_lag(pname, bname)
    cm = (S_GOLD if s_cm is None else s_cm) + by_circuit(R_RY, lambda i: P_ALL[pname][i] * (EV[i]["dur"] + rl[i]))
    cm = cm + by_circuit(F_RY, lambda i: N_F[i] * (EV[i]["dur"] + F_LAG[bname][i]))
    return cm / NCUST


TRUTH = (S_TRUE + by_circuit(R_RY, lambda i: EV[i]["n_out"] * (EV[i]["restored"] - EV[i]["onset"]))
         + by_circuit(F_RY, lambda i: EV[i]["n_out"] * (EV[i]["restored"] - EV[i]["onset"]))) / NCUST
GOLD = saidi("golden", "golden")
FAMILY = [("golden", "golden")] + [(p, "golden") for p in PN[1:]] + [("golden", b) for b in BN[1:]]
FAMILY += [(PN[1], BN[1]), (PN[3], BN[2]), (PN[5], BN[4]), (PN[8], BN[8]), (PN[2], BN[9]), (PN[4], BN[5]),
           (PN[1], BN[-1])]
FAM = [saidi(p, b) for p, b in FAMILY]

# a route: step 2's setting, step 3's setting (step 1 is replayed the same way on every careful route)
ROUTES = {
    "reflex": ("face", "recorded"),          # the ledger's counts and starts: both stumps lost
    "rigorous": ("face", "scada"),           # IEEE 1366 from the ledger, the start checked where SCADA timed it
    "generous": ("third", "nodefl"),         # every correction at full strength: a unit in three, every later call
    "calibrated": ("face", "scal"),          # the calling hazard read where SCADA holds the start, carried over
    "hedge": ("face", "recorded"),           # both signals noticed and kept as sensitivities
    "cutoff": ("callers", "cut 5-8 from 23"),  # filters in place of the two fits
}
SETTINGS = {"generous:gross-up": ("grossup", "nodefl"), "generous:no clock": ("third", "const"),
            "calibrated:a unit in three": ("third", "scal"), "calibrated:own gaps": ("face", "gaps"),
            "calibrated:calls over share": ("calls over share", "scal"),
            "calibrated:calls over share by block": ("calls over share by block", "scal"),
            "calibrated:calls floored": ("calls floored", "scal"),
            "calibrated:calls to thirds": ("calls to thirds", "scal"),
            "cutoff:from 22": ("callers", "cut 5-8 from 22"), "cutoff:5-9 from 0": ("callers", "cut 5-9 from 0"),
            "cutoff:4-8 from 2": ("callers", "cut 4-8 from 2"), "cutoff:5-8 from 2": ("callers", "cut 5-8 from 2")}
SAIDI_OF = {k: saidi(*v) for k, v in dict(ROUTES, **SETTINGS).items()}
DIRECT = saidi("face", "recorded", S_FACE)   # the ledger read raw: its counts, its starts, one end a lockout
LAT = {"S1": saidi("face", "golden"), "S2": saidi("golden", "recorded"), "S1+S2": SAIDI_OF["reflex"]}
OVER = {"S1": saidi("callers", "golden"), "S2": saidi("golden", "nodefl")}
SHORT = {"S1": ("third", "golden"), "S2": ("golden", "gaps")}   # the one-step fix once each mechanism is named


def call_of(x):
    return tuple(NAMES[c] for c in range(NC) if x[c] > LINE)


# ------------------------------------------------------------------------------------------------ figures, the spec
ON = [c for c in range(NC) if GOLD[c] > LINE]


def two_sentences(x):
    """A step's figure for every circuit that has one, stated in two sentences: the circuits the list names, and the
    circuits it leaves off."""
    live = [c for c in range(NC) if x[c] > 0]
    a, b = [c for c in live if c in ON], [c for c in live if c not in ON]
    if not a or not b:
        order = sorted(live, key=lambda c: -x[c])
        a, b = order[:len(order) // 2], order[len(order) // 2:]
    return a, b


CI_G, FCM_G = figures_of("golden", "golden")
FIG_SETS = {"1": ("breaker", S_GOLD, two_sentences(S_GOLD)), "2": ("banks", CI_G, two_sentences(CI_G)),
            "3": ("fuses", FCM_G, two_sentences(FCM_G))}


def fig_values(pname, bname):
    ci, fcm = figures_of(pname, bname)
    return {"1": S_GOLD, "2": ci, "3": fcm}


def fig_ids(v):
    return {"%s_%s" % (tag, NAMES[c].replace(" ", "")): float(v[step][c])
            for step, (tag, gold, (a, b)) in FIG_SETS.items() for c in a + b}


def build_spec():
    fam_fig = [fig_values(p, b) for p, b in FAMILY]
    lat_fig = {"S1": fig_values("face", "golden"), "S2": fig_values("golden", "recorded"),
               "S1+S2": fig_values("face", "recorded")}
    route_fig = {k: fig_values(*ROUTES[k]) for k in ("rigorous", "generous", "calibrated", "hedge", "cutoff")}
    short_fig = {s: fig_values(*SHORT[s]) for s in SHORT}
    # the bands: the family, and every rival the step's own record cannot reject
    admit = {"2": [p for p in P_RIV if not rejected_p(p)],
             "3": [b for b in B_NAMES if b not in [x for x, _ in B_VARIANTS] and not rejected_b(b)]}
    extra = {"2": [fig_values(p, "golden") for p in admit["2"]], "3": [fig_values("golden", b) for b in admit["3"]]}
    figures, ofs = [], {s: {} for s in SHORT}
    for step, (tag, gold, (a, b)) in FIG_SETS.items():
        for sent, group in (("on the list", a), ("off the list", b)):
            for c in group:
                fid = "%s_%s" % (tag, NAMES[c].replace(" ", ""))
                fam = [f[step][c] for f in fam_fig]
                wide = fam + [f[step][c] for f in extra.get(step, [])]
                lo, hi = min(wide + [gold[c]]), max(wide + [gold[c]])
                figures.append({"id": fid, "step": step, "sentence": "%s, %s" % (tag, sent), "golden": float(gold[c]),
                                "family": [float(v) for v in fam], "band": [float(lo), float(hi)],
                                "lattice": {k: float(v[step][c]) for k, v in lat_fig.items()},
                                "routes": {k: float(v[step][c]) for k, v in route_fig.items()}})
                for s, st in (("S1", "2"), ("S2", "3")):
                    if step == st:
                        ofs[s][fid] = float(short_fig[s][step][c])
    members = {NAMES[c]: {"lines": [LINE], "truth": float(TRUTH[c]), "golden": float(GOLD[c]),
                          "family": [float(f[c]) for f in FAM],
                          "routes": {"direct": float(DIRECT[c]), "rigorous": float(SAIDI_OF["rigorous"][c])}}
               for c in range(NC)}
    asmap = lambda x: {NAMES[c]: float(x[c]) for c in range(NC)}
    opens = {}
    for s in ("S1", "S2"):                   # the member each stump brings back: wrong on the reflex route, moved by
        cand = [c for c in range(NC) if (GOLD[c] > LINE) != (LAT[s][c] > LINE)     # the stump alone
                and (GOLD[c] > LINE) != (LAT["S1+S2"][c] > LINE)]
        room = lambda c: min(abs(GOLD[c] - LINE), abs(LAT[s][c] - LINE), abs(LAT["S1+S2"][c] - LINE))
        opens[s] = NAMES[max(cand, key=room)] if cand else NAMES[0]
    o, p, _ = small_group_share("golden")
    referee = {"slice": "the breaker lockouts, where SCADA times the loss of supply: the share of small laterals (3 to "
                        "10 services), dark 90 minutes or more, that had called inside 90 minutes",
               "covers_target": False, "truth": o, "golden": p,
               "rivals": {"direct": small_group_share("recorded")[1], "rigorous": small_group_share("scada")[1],
                          "no clock": small_group_share("const")[1]}}
    fals = {"check": "the reporting year's fuse and transformer outages: the later calls before the confirmation, over "
                     "what each model of the calling, fitted on the six years before, gives for them",
            "observes_target": False, "truth": 1.0, "golden": held_out_ratio("golden"),
            "rivals": {"generous": held_out_ratio("nodefl"), "calibrated": held_out_ratio("scal")}}
    run = {k: asmap(SAIDI_OF[k]) for k in ("generous", "calibrated", "hedge", "cutoff")}
    run.update({k: asmap(SAIDI_OF[k]) for k in SETTINGS})
    spec = {
        "task": "task22 architecture 4 (seed %d)" % SEED, "rubric": "v6", "call": "lines", "members": members,
        "stumps": {
            "S1": {"axis": "who", "opens": opens["S1"], "steps_left": 4, "precedents": ["L56", "L57", "L03"],
                   "said_out_loud": "A bank lockout takes out only the phases whose units opened, and the ledger "
                                    "counts every service behind the bank.",
                   "sides": {"over": asmap(OVER["S1"])},
                   "one_fact_shortcut": {"members": asmap(saidi(*SHORT["S1"])), "figures": ofs["S1"]}},
            "S2": {"axis": "when", "opens": opens["S2"], "steps_left": 4, "precedents": ["L53", "L57", "L60"],
                   "said_out_loud": "The ledger starts a fuse or transformer outage at its first call, and the "
                                    "services had been dark before anyone called.",
                   "sides": {"over": asmap(OVER["S2"])},
                   "one_fact_shortcut": {"members": asmap(saidi(*SHORT["S2"])), "figures": ofs["S2"]}}},
        "steps": {"1": {"title": "breaker lockouts: who the breaker fed, each section to its own restoration", "stumps": []},
                  "2": {"title": "recloser bank lockouts: the customers on the phases that opened", "stumps": ["S1"]},
                  "3": {"title": "fuse and transformer outages: from the loss of supply, not the first call", "stumps": ["S2"]}},
        "lattice": {k: asmap(v) for k, v in LAT.items()}, "figures": figures, "referee": referee, "falsification": fals,
        "run_routes": run}
    return spec, admit


def imposed(spec, admit, out=print):
    """Each rival of a hard step laid on that step's own record. Returns the failures, and the rivals that file the
    golden's call alone."""
    bad, filed = [], []
    gcall = call_of(GOLD)
    figs, _ = corelib._figures(spec, {})
    steps = corelib._steps(spec)
    shares = corelib._shares(steps)

    def priced(pname, bname, step):
        val = fig_ids(fig_values(pname, bname))
        call = call_of(saidi(pname, bname))
        mine = [f for f in figs if f.get("step") == step]
        each = sum(bool(corelib._earned_v6(f, val[f["id"]])) for f in mine)
        return (call, corelib._step_kept(figs, step, lambda f: val[f["id"]]), each, len(mine),
                corelib._score_v6(figs, shares, call == gcall, lambda f: val[f["id"]]))

    def show(t):
        return "%s: the record %.3f, the rival %.3f%s%s" % (t[0], t[1], t[2], "" if t[3] is None else ", z %+.1f" % t[3],
                                                           "  REJECTS" if t[4] else "")

    out("\nAUDIT  each rival of a hard step on that step's own record (a rival the record cannot reject joins the band)")
    for step, names, tests, rej, fam in (("2", list(P_RIV), p_tests, rejected_p, PN),
                                         ("3", [b for b in B_NAMES if b not in [x for x, _ in B_VARIANTS]], b_tests, rejected_b, BN)):
        out("  step %s" % step)
        for name in fam + REFUSED[step]:      # the battery: a rebuild stands on the record or is refused by it
            r = rej(name)
            out("    battery %-36s %s" % (name, "REFUSED by the record: not a variant" if r else "admitted"))
            for t in tests(name):
                if t[4] or name == "golden" or step == "2":
                    out("            " + show(t))
        if len(fam) < 6:
            bad.append("step %s: fewer than six rebuilds of the golden's conventions stand on the record" % step)
        for name in names:
            r = rej(name)
            call, kept, each, of, score = priced(name, "golden", step) if step == "2" else priced("golden", name, step)
            landed = call == gcall
            out("    rival   %-36s %s; alone it %s the call, lands %d of the step's %d figures (%.0f%% of its points), "
                "earns %.1f" % (name, "rejected" if r else "NOT REJECTED: in the band", "FILES" if landed else "misses",
                                each, of, 100 * kept, score))
            for t in tests(name):
                out("            " + show(t))
            if landed:
                filed.append("%s (step %s, %d of %d figures)" % (name, step, each, of))
            if not r and landed:
                bad.append("step %s: the rival '%s' stands on the record and files the golden's call: a catch" % (step, name))
            if landed and (kept > 0.5 + 1e-9 or 2 * each > of):
                bad.append("step %s: the rival '%s' lands the step's figures and files the call: a catch" % (step, name))
            if 2 * each > of:
                bad.append("step %s: the rival '%s' lands %d of the step's %d figures" % (step, name, each, of))
    return bad, filed


def audit(rc, spec, admit):
    bad, filed = imposed(spec, admit)
    for b in bad:
        print("AUDIT FAIL  " + b)
    if filed:
        print("AUDIT NOTE  rivals the record rejects that still file the golden's call when the other hard step is the "
              "golden's, each on half of its own step's figures or fewer: " + "; ".join(filed))
    if rc == 0 and not bad:
        print("AUDIT PASS  every rival of each hard step is rejected by that step's own record and lands half of its "
              "step's figures or fewer; none that stands on the record files the call")
    return 1 if (rc or bad) else 0


def detail():
    print("seed %d: %d laterals, %d transformers, %d services, %d tickets, %d of them opened on a declared major event "
          "day and left out; in the index and the fits %d breaker, %d bank, %d fuse and transformer; %d calls" % (
              SEED, NL, NT, NHH, len(EV), int(MED_OPEN.sum()), len(S_IDX), len(R_IDX), len(F_IDX), len(CALLS)))
    print("the reporting year: %d breaker lockouts, %d bank lockouts, %d fuse and transformer outages; %d recloser banks; "
          "%d breaker operations SCADA timed that reclosed and held" % (
              sum(1 for i in S_IDX if IN_RY[i]), len(R_RY), len(F_RY), sum(len(c[4]) - 1 for c in CIRC), len(MOMENT)))
    g = B_MODEL["golden"]
    print("hazard fitted (weekday, calls an hour): " + " ".join("%.3f" % g["h"][g["btab"][x, 0]] for x in range(24)))
    print("share left after confirmation: fitted %.3f (world %.2f); minutes to the first call where SCADA timed the "
          "trip: median %.2f" % (g["delta"], DELTA, S_LAG))
    print("clock blocks %s: first reports of one to three services %s; faults SCADA timed %s; the golden predicts %s" % (
        BLOCKS, np.round(CLOCK_OBS, 3), np.round(CLOCK_FAULT, 3), np.round(clock_pred("golden"), 3)))
    fw = B_MODEL["mean wait by size, forward"]
    print("mean minutes from a fault to the first call, by households behind the device (forward, the golden's fitted "
          "calling): " + ", ".join("%d: %.0f" % (n, forward_wait(fw, n)) for n in (1, 2, 3, 5, 12, 40)))
    ci_t = by_circuit(R_RY, lambda i: P_TRUE[i])
    f_t = by_circuit(F_RY, lambda i: N_F[i] * (EV[i]["restored"] - EV[i]["onset"]))
    print("\n%-15s %5s | %9s | %6s %6s %6s %6s %6s %6s %6s | %8s %8s %8s %8s %8s %8s" % (
        "circuit", "N", "S cm", "CI tru", "golden", "face", "third", "caller", "gross", "map", "F cm tru", "golden",
        "recorded", "gaps", "nodefl", "scal"))
    for c in range(NC):
        ci = {p: by_circuit(R_RY, lambda i: P_ALL[p][i])[c] for p in ("golden", "face", "third", "callers", "grossup", PN[1])}
        fc = {b: by_circuit(F_RY, lambda i: N_F[i] * (EV[i]["dur"] + F_LAG[b][i]))[c] for b in ("golden", "recorded", "gaps", "nodefl", "scal")}
        print("%-15s %5d | %9.0f | %6.0f %6.0f %6.0f %6.0f %6.0f %6.0f %6.0f | %8.0f %8.0f %8.0f %8.0f %8.0f %8.0f" % (
            NAMES[c], NCUST[c], S_GOLD[c], ci_t[c], ci["golden"], ci["face"], ci["third"], ci["callers"], ci["grossup"],
            ci[PN[1]], f_t[c], fc["golden"], fc["recorded"], fc["gaps"], fc["nodefl"], fc["scal"]))
    print("\nSAIDI, minutes (line %.0f)" % LINE)
    cols = [("truth", TRUTH), ("golden", GOLD), ("fam lo", np.min(FAM, 0)), ("fam hi", np.max(FAM, 0)),
            ("S1 lost", LAT["S1"]), ("S2 lost", LAT["S2"]), ("reflex", LAT["S1+S2"]), ("direct", DIRECT),
            ("rigor", SAIDI_OF["rigorous"]), ("gener", SAIDI_OF["generous"]), ("calib", SAIDI_OF["calibrated"]),
            ("cutoff", SAIDI_OF["cutoff"]), ("S1 over", OVER["S1"]), ("S2 over", OVER["S2"]),
            ("S1 fix", saidi(*SHORT["S1"])), ("S2 fix", saidi(*SHORT["S2"]))]
    print("%-15s " % "circuit" + " ".join("%7s" % k for k, _ in cols))
    for c in range(NC):
        print("%-15s " % NAMES[c] + " ".join("%7.1f" % v[c] for _, v in cols))
    for k, v in cols:
        print("  call %-8s %s" % (k, ", ".join(call_of(v))))
    for k in SETTINGS:
        print("  setting %-28s %s" % (k, ", ".join(call_of(SAIDI_OF[k]))))
    print("\nthe steps left out alone and in pairs (a step left out takes the ledger's figure for it), SAIDI and the call")
    left = [("step 1", saidi("golden", "golden", S_FACE)), ("step 2", LAT["S1"]), ("step 3", LAT["S2"]),
            ("steps 1 and 2", saidi("face", "golden", S_FACE)), ("steps 1 and 3", saidi("golden", "recorded", S_FACE)),
            ("steps 2 and 3", LAT["S1+S2"]), ("all three", DIRECT)]
    for k, x in left:
        print("  %-14s %s | %s" % (k, " ".join("%6.1f" % v for v in x), ", ".join(call_of(x))))
    print("  breaker customer-minutes, the switching log replayed against the ledger's one count and one end: " + "; ".join(
        "%s %.0f against %.0f" % (NAMES[c], S_GOLD[c], S_FACE[c]) for c in range(NC) if S_GOLD[c] > 0 or S_FACE[c] > 0))
    ci_f, fc_r = figures_of("face", "recorded")
    print("  the ledger's customers interrupted on bank lockouts over the golden's: %.2f to %.2f across the circuits; the "
          "ledger's fuse and transformer customer-minutes over the golden's: %.2f to %.2f" % (
              float(np.min(ci_f / CI_G)), float(np.max(ci_f / CI_G)), float(np.min(fc_r / FCM_G)), float(np.max(fc_r / FCM_G))))
    print("\nthe rival matrix: step 2's figure (rows) with step 3's (columns), the circuits filed wrong; 0 is the golden's "
          "call. Step 1 replayed throughout")
    rows = ["golden"] + list(P_RIV)
    colz = ["golden", "recorded", "scada", "gaps", "const", "nodefl", "scal", "mean wait by size, forward"] + [
        b for b in B_RULES if b.startswith("rate at")] + ["cut 5-8 from 23", "cut 4-8 from 2"]
    gset = set(call_of(GOLD))
    print("  %-28s %s" % ("", " ".join("%8s" % c.replace("rate at the call's hour, cap ", "rate ").replace(
        "mean wait by size, forward", "forward")[:8] for c in colz)))
    hits = []
    for r in rows:
        cells = []
        for c in colz:
            k = len(gset ^ set(call_of(saidi(r, c))))
            cells.append(k)
            if k == 0 and (r, c) != ("golden", "golden") and not (r == "golden" and c in BN):
                hits.append("%s with %s" % (r, c))
        print("  %-28s %s" % (r, " ".join("%8d" % k for k in cells)))
    print("  crude figures on a hard step that still file the golden's call (%d pairs; each earns the call, step 1 and "
          "instruction following, 45 on the v6 shape where neither step's criteria are met): %s" % (len(hits), "; ".join(hits)))
    print("\nthe battery, SAIDI by rebuild (step 2's convention, step 3's convention)")
    for (pn, bn), x in zip(FAMILY, FAM):
        print("  %-28s %-34s %s" % (pn, bn, " ".join("%6.1f" % v for v in x)))
    print("readiness spread fitted where SCADA timed the trip: shape %s (world 6)" % B_MODEL["households differ in readiness"]["spread"])
    size = np.zeros(3, int)                   # the archive's bank lockouts by the units the fit says opened
    for ci in range(NC):
        for k in P_INFO[ci]["W"].argmax(1):
            size[SUB_SIZE[k] - 1] += 1
    world = np.bincount([len(EV[i]["phases"]) for i in R_IDX], minlength=4)[1:]
    print("bank lockouts by units opened, most likely out-set: one %d, two %d, three %d of %d (world %d, %d, %d)" % (
        size[0], size[1], size[2], size.sum(), world[0], world[1], world[2]))
    print("\nforcing: each fitted input of the golden moved by a fifth, the SAIDI nearest the line and the call")
    g0 = B_MODEL["golden"]
    moves = [("share left after confirmation x 0.8", b_model(delta=g0["delta"] * 0.8)),
             ("share left after confirmation x 1.2", b_model(delta=g0["delta"] * 1.2))]
    for f in (0.8, 1.2):
        m = dict(g0)
        m["h"] = g0["h"] * f
        moves.append(("calling rate x %.1f" % f, m))
        m = dict(g0)
        m["react"] = g0["react"] * f
        moves.append(("minutes to the phone x %.1f" % f, m))
    for name, m in moves:
        B_MODEL[name] = m
        F_LAG[name] = lags(name, F_RY, N_F)
        x = saidi("golden", name)
        j = int(np.argmin(np.abs(x - LINE)))
        print("  %-38s nearest %s %.1f; call %s" % (name, NAMES[j], x[j], "holds" if call_of(x) == call_of(GOLD) else
                                                 "MOVES to " + ", ".join(call_of(x))))
    for name in ("stray rate halved", "stray rate 0.005", "even prior on units"):
        x = saidi(name, "golden")
        j = int(np.argmin(np.abs(x - LINE)))
        print("  %-38s nearest %s %.1f; call %s" % (name, NAMES[j], x[j], "holds" if call_of(x) == call_of(GOLD) else
                                                 "MOVES to " + ", ".join(call_of(x))))
    num = den = 0.0                           # the stray rate the golden carries (0.002), measured on its own fit
    for ci in range(NC):
        f = P_INFO[ci]
        outside = (1.0 - f["W"] @ SUB_HAS[:, f["z"]]) * f["S"]
        num += float((f["Y"] * outside).sum())
        den += float((LAT_N[f["lats"]][None, :] * outside).sum())
    print("stray calls a service a lockout, from the laterals the fit leaves outside each out-set: %.4f (%.0f calls over "
          "%.0f services; the golden carries 0.002, the battery 0.001 and 0.005)" % (num / den, num, den))


if __name__ == "__main__":
    if "--detail" in sys.argv:
        detail()
    spec, admit = build_spec()
    rc = corelib.run(spec)
    sys.exit(audit(rc, spec, admit))
