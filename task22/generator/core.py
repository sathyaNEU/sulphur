#!/usr/bin/env python3
"""task22 core: Waitaki-Canterbury Grid Lines, the yearly review of the post-trip reconditioning clause of MS-TX-07 for
2027/28 and the seven replacement units.

One coupled simulation, generated locally and modelled on what a New Zealand lines company holds (an asset register
and work orders by equipment number, a SCADA load feed and sequence of events by point name, outage tickets, a NIWA
station record). Nothing is written from the form an analysis fits: winding temperature follows load and weather
(the loading-guide rise), a relay trips at its setting unless the control room sheds load in time, a trip leaves the
oil degraded until the single reconditioning rig reaches the bay, supply returns feeder by feeder through whatever
ties the site has, and the control system's point names change when a site is migrated or a board is rebuilt.

The file computes, from arrays shaped like the shipped records, each step's result the careful way and the short
ways, the process's own answer by re-running the world, and hands the proof to corelib.
"""
import os, sys, zlib, warnings
import numpy as np, pandas as pd
from scipy.optimize import minimize
from scipy.special import expit, logsumexp, log_ndtr, ndtr
from scipy import sparse

warnings.filterwarnings("ignore", category=RuntimeWarning)   # medians over days no point reported

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", ".claude", "skills", "stumping"))

SEED = int(os.environ.get("T22_SEED", "22340"))
K_UNITS = 7                                                  # replacement units on order
CAND_MIN = 5                                                 # thermal trips on the record that make a bay a candidate
NAME_DRAW = 6                                                # the draw of the control system's naming history

# ---------------------------------------------------------------------------------------------- 0. the calendar
SIM0 = np.datetime64("2017-07-01"); ARCH0 = np.datetime64("2019-04-01")      # the archive opens with the 2019/20 year
REC1 = np.datetime64("2026-10-31"); FUT1 = np.datetime64("2028-03-31")       # records end; the works year under review ends
CUTOVER = np.datetime64("2024-04-01")                                        # CanterGrid replaced the CG2 master station
ALLDAYS = np.arange(SIM0, FUT1 + np.timedelta64(1, "D"))
PDI = pd.DatetimeIndex(ALLDAYS)
DOY = PDI.dayofyear.values; MONTH = PDI.month.values; YEAR = PDI.year.values
SEAS = np.cos(2 * np.pi * (DOY - 25) / 365.25)               # the year's warmth, peaking in late January
SUMMER = (MONTH >= 11) | (MONTH <= 3)                        # the company's summer, 1 November to 31 March
SUMYR = np.where(MONTH >= 7, YEAR, YEAR - 1)                 # a July-to-June year, named by its November
HOT = (MONTH >= 10) | (MONTH <= 4)
WORKDAY = PDI.dayofweek.values < 5
def di(s): return int(np.searchsorted(ALLDAYS, np.datetime64(s)))
TA = di("2019-04-01"); TR = di("2026-10-31") + 1; TC = di("2024-04-01"); TALL = len(ALLDAYS)
SCEN = list(range(2019, 2026))                               # the seven full summers on the record
SUMMERS = SCEN

def rs(seed, *k):
    return np.random.default_rng([seed, *k])

P = dict(u_sd=0.14, cap=(0.80, 0.90), foul=(0.14, 2.0, 1.5), foul_cap=7.0, load_sd=0.03, sig=12.0, d_oil=6.0,
         pf=(0.16, 0.012, 0.012), target=270, trip=125.0, jobdur=(4, 8))
CAP_SHARE = 0.97                                             # the capacity clause's loading line (share of the MW rating)
CAP_SUMMERS = 1                                              # ... reached in any recorded summer

# ---------------------------------------------------------------------------------------------- 1. the fleet
REGIONS = ["Mid Canterbury", "South Canterbury", "Mackenzie", "North Otago", "Waitaki Valley"]
BASE = np.array([17.4, 16.7, 15.2, 16.1, 16.6]); AMP = np.array([6.3, 5.8, 8.3, 5.7, 6.6]); FOE = np.array([1.0, 0.85, 0.7, 0.8, 0.9])

def build_fleet(seed, p):
    g = rs(seed, 1)
    n_sub = int(g.integers(164, 181))
    reg = g.choice(5, n_sub, p=[0.33, 0.27, 0.08, 0.21, 0.11])
    kind = np.array([g.choice(["irr", "urb", "mix"], p=([0.60, 0.22, 0.18] if r != 2 else [0.25, 0.25, 0.50])) for r in reg])
    nb = np.array([g.choice([1, 2, 3], p=([0.66, 0.32, 0.02] if k == "irr" else [0.30, 0.62, 0.08])) for k in kind])
    site_u = np.exp(g.normal(np.log(0.70), p["u_sd"], n_sub))
    site_cap = g.uniform(p["cap"][0], p["cap"][1], n_sub)    # the planners' transfer limit, as a share of nameplate
    rows = []
    for s in range(n_sub):
        sizes = [2.5, 5, 7.5, 10, 15, 20]
        pm = [0.20, 0.38, 0.27, 0.11, 0.03, 0.01] if nb[s] == 1 else [0.03, 0.20, 0.30, 0.27, 0.14, 0.06]
        for b in range(nb[s]):
            yr = int(np.clip(g.normal(1987, 14), 1958, 2016))
            rows.append(dict(site=s, pos=b + 1, reg=int(reg[s]), kind=str(kind[s]), nb=int(nb[s]), mva=float(g.choice(sizes, p=pm)), year=yr,
                             u=float(min(site_u[s] * np.exp(g.normal(0, 0.08)), site_cap[s] * np.exp(g.normal(0, 0.02))))))
    bays = pd.DataFrame(rows); n = len(bays)
    age = 2019 - bays.year.values
    # permanent traits of a unit that no file records (kelvin of extra winding rise)
    fouling = np.minimum(np.where(g.random(n) < p["foul"][0], g.gamma(p["foul"][1], p["foul"][2], n), g.gamma(1.2, 0.6, n)), p["foul_cap"])
    enclosure = np.where(g.random(n) < 0.22, g.uniform(1.5, 4.5, n), 0.0)
    pocket = g.normal(0, 2.0, n)
    bays["delta"] = fouling + enclosure + pocket + 0.04 * (age - 32)
    bays["rated_mw"] = 0.95 * bays.mva                       # the register's MW rating at the planning power factor
    # how supply comes back after a unit is lost (site plant, fixed)
    g2 = rs(seed, 8)
    bays["nfeed"] = g2.integers(2, 6, n)
    site = dict(remote=g2.gamma(4.0, 14.0, n_sub) + 18,     # minutes for a fault crew to reach the site
                p_ok=np.clip(g2.beta(7, 2.2, n_sub), 0.35, 0.97))   # how often the bus-tie changeover scheme works
    shares = []; ties = []
    for i in range(n):
        k = int(bays.nfeed[i]); sh = g2.dirichlet(np.full(k, 3.0)); shares.append(sh)
        ties.append(g2.choice(["remote", "manual", "none"], k, p=[0.35, 0.45, 0.20]))
    return dict(n_sub=n_sub, reg=reg, kind=kind, nb=nb, bays=bays, n=n, site=site, shares=shares, ties=ties)

def weather(g, idx, ya, c0=0.0, l0=None):
    """Daily regional maximum temperature and mean wind for the contiguous day indices idx."""
    n = len(idx); seas = SEAS[idx]
    common = np.zeros(n); loc = np.zeros((5, n)); e = g.normal(0, 1, n); el = g.normal(0, 1, (5, n))
    cp = c0; lp = np.zeros(5) if l0 is None else l0
    for t in range(n):
        cp = 0.60 * cp + 3.0 * e[t]; lp = 0.40 * lp + 1.6 * el[:, t]
        common[t] = cp; loc[:, t] = lp
    foehn = (g.random(n) < np.where(seas > 0.3, 0.085, 0.02)) * g.gamma(3.0, 2.2, n)       # nor'wester days
    yan = np.array([ya[y] for y in SUMYR[idx]])
    base = BASE[:, None] + AMP[:, None] * seas[None, :]
    tmax = base + common[None, :] + loc + foehn[None, :] * FOE[:, None] + yan[None, :]
    wind = np.clip(g.gamma(3.0, 1.3, (5, n)) + 0.8 * (foehn[None, :] > 0), 0.3, None)
    anom = tmax - base
    a3 = np.stack([np.convolve(a, np.ones(3) / 3, mode="full")[:n] for a in anom])
    return dict(tmax=tmax, wind=wind, anom3=a3)

def season_factor(kind, seas, a3):
    """Per-unit daily peak loading by customer class: irrigation follows the season and a dry spell, towns peak in winter."""
    irr = 0.46 + 0.54 * np.clip(seas, 0, 1) ** 0.6 + 0.012 * np.clip(a3, -4, 9) * (seas > 0.15)
    urb = 0.80 - 0.20 * seas + 0.004 * np.clip(a3, 0, 9) * (seas > 0.3)
    mix = 0.72 + 0.16 * np.abs(seas) + 0.006 * np.clip(a3, -4, 9) * (seas > 0.15)
    return np.where(kind == "irr", irr, np.where(kind == "urb", urb, mix))

def hotspot_rise(K):
    """Winding hot-spot rise over ambient at per-unit load K (the loading guide's steady-state form: top-oil rise 52 K at
    rating with loss ratio 6 and oil exponent 0.8, hot-spot gradient 26 K with winding exponent 1.3)."""
    return 52.0 * ((1 + 6.0 * K ** 2) / 7.0) ** 0.8 + 26.0 * K ** 1.3

def scenario_days(idx, y1, y2):
    """Record day indices whose weather stands in for the days idx: the 2026 summer-year takes y1's, 2027 takes y2's."""
    out = np.empty(len(idx), int)
    for k, t in enumerate(idx):
        sy = SUMYR[t]; off = t - di("%d-07-01" % sy)
        out[k] = min(di("%d-07-01" % (y1 if sy == 2026 else y2)) + off, TR - 1)
    return out

class World:
    def __init__(self, seed, **kw):
        self.seed = seed; self.p = p = dict(P, **kw)
        self.F = F = build_fleet(seed, p); b = F["bays"]; self.n = n = F["n"]
        self.regb = b.reg.values.astype(int); self.kindb = np.array(b.kind.tolist(), dtype="U3")
        g = rs(seed, 2)
        self.ya = dict(zip(range(2016, 2029), g.normal(0, 0.6, 13)))
        idx = np.arange(TR)
        self.W = weather(g, idx, self.ya)
        sf = season_factor(self.kindb[:, None], SEAS[idx][None, :], self.W["anom3"][self.regb])
        self.K = b.u.values[:, None] * sf * np.exp(rs(seed, 3).normal(0, p["load_sd"], (n, TR)))
        eps = rs(seed, 4).normal(0, p["sig"], (n, TR))       # day-to-day spread of the peak winding temperature
        cool = 1.0 - 0.012 * (self.W["wind"][self.regb] - 3.9)
        self.M0 = self.W["tmax"][self.regb] + hotspot_rise(self.K) * cool + b.delta.values[:, None]
        self.U = rs(seed, 5).random((n, TR))
        self.jobdur = rs(seed, 6).integers(p["jobdur"][0], p["jobdur"][1], 6000)   # working days on site per job
        self.rig_down = self._rig_calendar()
        self.TRIP = p["trip"]
        # one constant sets the thermal scale so that the fleet trips a few dozen times a year
        self.HS0 = self.M0 + eps
        self.shift = self._calibrate(p["target"])
        self.HS = self.HS0 + self.shift
        self.busy = self._busy(self.HS)

    def _rig_calendar(self):
        down = np.zeros(TALL, bool)
        for y in range(2017, 2028):
            i = di("%d-12-21" % y); down[i:i + 18] = True
        for a, k in (("2020-03-26", 49), ("2021-08-18", 21), ("2022-05-30", 64), ("2024-07-08", 26)):
            i = di(a); down[i:i + k] = True
        return down

    def _busy(self, hs):
        ex = hs >= self.TRIP - 12.0                           # bays in alarm that day, by region
        return np.stack([ex[self.regb == r].sum(0) for r in range(5)])[self.regb]

    def pfail(self, hs, busy):
        """Chance the control room does not shed load in time once the relay is past its setting."""
        a, s, c = self.p["pf"]
        return np.clip(a + s * (hs - self.TRIP) + c * (busy - 4), 0.04, 0.85)

    def _calibrate(self, target):
        lo, hi = -25.0, 25.0; sl = slice(TA, TR)
        for _ in range(28):
            mid = 0.5 * (lo + hi); hs = self.HS0[:, sl] + mid
            e = np.where(hs >= self.TRIP, self.pfail(hs, self._busy(hs)), 0.0).sum()
            if e > target: hi = mid
            else: lo = mid
        return 0.5 * (lo + hi)

    def run(self, d_oil=None):
        """The record: every day from the start of the simulation to the end of the records."""
        n = self.n; d = self.p["d_oil"] if d_oil is None else d_oil
        state = np.zeros(n, bool); out_until = np.full(n, -1); queue = []; job = None; jn = 0
        trips = []; jobs = []; raised = {}
        for t in range(TR):
            if WORKDAY[t] and not self.rig_down[t]:
                if job is None and queue:
                    b_ = queue.pop(0); job = [b_, int(self.jobdur[jn]), t]; jn += 1
                if job is not None:
                    job[1] -= 1
                    if job[1] <= 0:
                        state[job[0]] = False; out_until[job[0]] = t
                        jobs.append((job[0], raised.pop(job[0]), job[2], t)); job = None
            ins = out_until < t
            if job is not None: ins[job[0]] = False
            hs = self.HS[:, t] + d * state
            trip = ins & (hs >= self.TRIP) & (self.U[:, t] < self.pfail(hs, self.busy[:, t]))
            for b_ in np.flatnonzero(trip):
                trips.append((b_, t, bool(state[b_])))
                if not state[b_]:
                    state[b_] = True; queue.append(b_); raised[b_] = t
        tr = pd.DataFrame(trips, columns=["bay", "day", "waiting"])
        jb = pd.DataFrame(jobs, columns=["bay", "raised", "start", "done"])
        end = dict(state=state.copy(), queue=list(queue), job=None if job is None else list(job), raised=dict(raised), jn=jn,
                   out_until=out_until.copy())
        return tr, jb, end

    def forward(self, end, R=147, suspend_from="2027-04-01", count=("2027-11-01", "2028-03-31")):
        """The days after the records, replicated on the recorded summers' weather with fresh day-to-day draws, two arms
        on common draws: the clause kept, and no reconditioning job started from suspend_from. Per-bay trips in the
        counting window under each arm, the jobs the kept arm starts in the works year, the bays awaiting at
        suspend_from."""
        n = self.n; b = self.F["bays"]; d = self.p["d_oil"]
        idx = np.arange(TR, TALL); nf = len(idx); ts = di(suspend_from); c0, c1 = di(count[0]), di(count[1])
        tripsK = np.zeros((R, n)); tripsS = np.zeros((R, n)); jobsK = np.zeros(R); await_ = np.zeros((R, n))
        for r in range(R):
            g = rs(self.seed, 100, r)
            src = scenario_days(idx, SCEN[r % 7], SCEN[(r // 7) % 7])
            tmax = self.W["tmax"][:, src]; wind = self.W["wind"][:, src]; a3 = self.W["anom3"][:, src]
            sf = season_factor(self.kindb[:, None], SEAS[idx][None, :], a3[self.regb])
            K = b.u.values[:, None] * sf * np.exp(g.normal(0, self.p["load_sd"], (n, nf)))
            cool = 1.0 - 0.012 * (wind[self.regb] - 3.9)
            hs0 = tmax[self.regb] + hotspot_rise(K) * cool + b.delta.values[:, None] + g.normal(0, self.p["sig"], (n, nf)) + self.shift
            busy = self._busy(hs0); U = g.random((n, nf))
            arms = [dict(state=end["state"].copy(), out=end["out_until"].copy(), queue=list(end["queue"]),
                         job=None if end["job"] is None else list(end["job"]), jn=end["jn"]) for _ in (0, 1)]
            for k, t in enumerate(idx):
                for arm, A in enumerate(arms):
                    if WORKDAY[t] and not self.rig_down[t]:
                        if A["job"] is None and A["queue"] and not (arm == 1 and t >= ts):
                            b_ = A["queue"].pop(0); A["job"] = [b_, int(self.jobdur[A["jn"]]), t]; A["jn"] += 1
                            if arm == 0 and ts <= t <= c1: jobsK[r] += 1
                        if A["job"] is not None:
                            A["job"][1] -= 1
                            if A["job"][1] <= 0:
                                A["state"][A["job"][0]] = False; A["out"][A["job"][0]] = t; A["job"] = None
                    ins = A["out"] < t
                    if A["job"] is not None: ins[A["job"][0]] = False
                    hs = hs0[:, k] + d * A["state"]
                    trip = ins & (hs >= self.TRIP) & (U[:, k] < self.pfail(hs, busy[:, k]))
                    if trip.any():
                        new = trip & ~A["state"]; A["state"] |= trip; A["queue"].extend(np.flatnonzero(new).tolist())
                        if c0 <= t <= c1: (tripsK if arm == 0 else tripsS)[r] += trip
                    if arm == 0 and t == ts: await_[r] = A["state"]
        return dict(K=tripsK, S=tripsS, jobsK=jobsK, awaiting=await_)

# ---------------------------------------------------------------------------------------------- 2. step 1
# What the records hold for step 1: thermal trips and reconditioning dates by equipment number (work orders), the
# station record, the register's customer class. The panel is one row per bay and warm-season day in service.

def panel(X, rec, jb, end):
    n = X.n
    state = np.zeros((n, TR), bool); ins = np.ones((n, TR), bool)
    for b_, ra, st, dn in zip(jb.bay, jb.raised, jb.start, jb.done):
        state[b_, ra + 1:dn + 1] = True; ins[b_, st:dn + 1] = False
    for b_, ra in end["raised"].items(): state[b_, ra + 1:] = True
    if end["job"] is not None: ins[end["job"][0], end["job"][2]:] = False
    y = np.zeros((n, TR), bool); y[rec.bay.values, rec.day.values] = True
    days = np.flatnonzero(HOT[:TR] & (np.arange(TR) >= TA))
    keep = ins[:, days]; bi, dj = np.nonzero(keep)
    return dict(bay=bi, day=days[dj], y=y[:, days][keep].astype(float), s=state[:, days][keep].astype(float),
                s0=state[:, TA].astype(float), state=state, ins=ins, ymat=y)

FORMS = {"sq": ("tmax_sq",), "lin": (), "cube": ("tmax_sq", "tmax_cu"), "region": ("tmax_sq", "region"),
         "attrs": ("tmax_sq", "age"), "lag": ("tmax_sq", "tmax_lag"), "nowind": ("tmax_sq", "-wind"),
         "no_s0": ("tmax_sq", "-wait0"), "year": ("tmax_sq", "year")}

def feats(X, bay, day, s, s0, form="sq"):
    """Covariates the records hold for a bay-day: the station's weather, the site's customer class, the calendar, whether
    the bay was awaiting reconditioning that day and whether it already was when the archive opens."""
    reg = X.regb[bay]; kind = X.kindb[bay]; opt = FORMS[form]; tx = X.W["tmax"]
    tm = (tx[reg, day] - 24.0) / 5.0
    t3 = ((tx[reg, day] + tx[reg, np.maximum(day - 1, 0)] + tx[reg, np.maximum(day - 2, 0)]) / 3.0 - 22.0) / 5.0
    seas = SEAS[day]; irr = (kind == "irr") * 1.0; urb = (kind == "urb") * 1.0
    cols = [np.ones(len(bay)), s, tm, t3, irr, urb, irr * seas, urb * seas, seas]
    if "-wait0" not in opt: cols.append(s0[bay])
    if "-wind" not in opt: cols.append(X.W["wind"][reg, day] - 3.9)
    if "tmax_sq" in opt: cols.append(tm ** 2)
    if "tmax_cu" in opt: cols.append(tm ** 3)
    if "tmax_lag" in opt: cols.append((tx[reg, np.maximum(day - 1, 0)] - 24.0) / 5.0)
    if "region" in opt: cols += [(reg == r) * 1.0 for r in (1, 2, 3, 4)]
    if "year" in opt: cols += [(SUMYR[day] == yy) * 1.0 for yy in SCEN[1:]]
    if "age" in opt:
        b = X.F["bays"]; cols += [(2019 - b.year.values[bay] - 32) / 15.0, (b.nb.values[bay] == 1) * 1.0]
    return np.column_stack(cols)

def gh(q):
    x, wt = np.polynomial.hermite_e.hermegauss(q); wt = wt / wt.sum()
    return x, np.log(wt)

def link_parts(eta, link):
    """log p, log(1 - p) and their derivatives in the index."""
    if link == "logit":
        lp = -np.logaddexp(0, -eta); lq = -np.logaddexp(0, eta); p = np.exp(lp)
        return lp, lq, 1 - p, -p
    if link == "cloglog":
        ee = np.exp(np.clip(eta, -30, 3)); p = np.clip(-np.expm1(-ee), 1e-300, 1)
        return np.log(p), -ee, ee * (1 - p) / p, -ee
    lp = log_ndtr(eta); lq = log_ndtr(-eta); ld = -0.5 * eta ** 2 - 0.9189385332046727
    return lp, lq, np.exp(ld - lp), -np.exp(ld - lq)

def link_p(eta, link):
    return np.exp(link_parts(eta, link)[0])

def fit(Xm, y, bay, nb, link="probit", pooled=False, x0=None, q=20, mass=None):
    """Maximum likelihood for P(trip) = F(x'b + u_i): u_i normal (Gauss-Hermite, q nodes), or with mass=k a discrete
    distribution on k free support points. pooled=True drops u_i. Rows sharing a covariate vector are evaluated once."""
    p = Xm.shape[1]
    mu = Xm[:, 1:].mean(0); sd = Xm[:, 1:].std(0); sd[sd == 0] = 1.0
    Z = Xm.copy(); Z[:, 1:] = (Xm[:, 1:] - mu) / sd
    Xu, inv = np.unique(Z, axis=0, return_inverse=True); inv = inv.ravel(); C = len(Xu)
    A = sparse.csr_matrix((np.ones(len(bay)), (bay, inv)), shape=(nb, C)); AT = A.T.tocsr()
    tr = np.flatnonzero(y > 0); tb = bay[tr]; tc = inv[tr]
    B = sparse.csr_matrix((np.ones(len(tr)), (tb, np.arange(len(tr)))), shape=(nb, len(tr)))
    nodes, lgw = (np.zeros(1), np.zeros(1)) if pooled else ((None, None) if mass else gh(q))
    def unpack(th):
        beta = th[:p]
        if pooled: return beta, np.zeros(1), np.zeros(1), 1.0
        if mass:
            lw = np.concatenate([[0.0], th[p + mass:p + 2 * mass - 1]]); return beta, th[p:p + mass], lw - logsumexp(lw), 1.0
        sig = np.exp(th[p]); return beta, sig * nodes, lgw, sig
    def core(th):
        beta, off, lw, sig = unpack(th)
        lp, lq, dlp, dlq = link_parts((Xu @ beta)[:, None] + off[None, :], link)
        L = A @ lq + B @ (lp[tc] - lq[tc]) + lw[None, :]
        lb = logsumexp(L, axis=1)
        return beta, off, lw, sig, dlp, dlq, lb, np.exp(L - lb[:, None])
    def nll(th):
        beta, off, lw, sig, dlp, dlq, lb, r = core(th)
        G = (AT @ r) * dlq; gt = r[tb] * (dlp[tc] - dlq[tc])
        g = np.zeros(len(th)); g[:p] = Xu.T @ G.sum(1) + Xu[tc].T @ gt.sum(1)
        col = G.sum(0) + gt.sum(0)
        if mass: g[p:p + mass] = col; g[p + mass:] = (r.sum(0) - nb * np.exp(lw))[1:]
        elif not pooled: g[p] = (col * nodes).sum() * sig
        return -lb.sum(), -g
    if x0 is None:
        x0 = np.zeros(p + (0 if pooled else (2 * mass - 1 if mass else 1)))
        x0[0] = np.log(max(y.mean(), 1e-6)) if link != "probit" else -3.0
        if mass: x0[p:p + mass] = np.linspace(-1.5, 2.5, mass) * (0.45 if link == "probit" else 1.0)
        elif not pooled and link == "probit": x0[p] = np.log(0.5)
    res = minimize(nll, x0, jac=True, method="L-BFGS-B", options=dict(maxiter=500, maxfun=700))
    beta, off, lw, sig, dlp, dlq, lb, r = core(res.x)
    braw = beta.copy(); braw[1:] = beta[1:] / sd; braw[0] = beta[0] - (beta[1:] * mu / sd).sum()
    return dict(beta=braw, off=off, lw=lw, post=r, ll=-res.fun, link=link, x=res.x, nfev=res.nfev)

def share_owed(X, Pn, f, form):
    """Of the trips taken while awaiting reconditioning, the share the fit owes to the wait."""
    m = (Pn["y"] > 0) & (Pn["s"] > 0); bay = Pn["bay"][m]; day = Pn["day"][m]; k = int(m.sum())
    e1 = (feats(X, bay, day, np.ones(k), Pn["s0"], form) @ f["beta"])[:, None] + f["off"][None, :]
    e0 = (feats(X, bay, day, np.zeros(k), Pn["s0"], form) @ f["beta"])[:, None] + f["off"][None, :]
    return float((f["post"][bay] * (1 - link_p(e0, f["link"]) / link_p(e1, f["link"]))).sum(1).mean())

def completion_hazard(Pn, jb, by="month"):
    """Daily chance an awaiting bay's reconditioning is finished, from the record."""
    st = Pn["state"][:, TA:TR]; mon = MONTH[TA:TR]; done = jb[jb.done >= TA]; dm = MONTH[done.done.values]
    if by == "flat": return np.full(12, len(done) / max(st.sum(), 1.0))
    return np.array([(dm == m).sum() / max(st[:, mon == m].sum(), 1.0) for m in range(1, 13)])

def winter_carry(Pn):
    """Of the bays awaiting on 30 April, the share still awaiting on 1 October, over the winters on the record."""
    num = den = 0.0
    for y in range(2019, 2027):
        a = di("%d-04-30" % y); b = di("%d-10-01" % y)
        if b >= TR or a < TA: continue
        aw = Pn["state"][:, a]; den += aw.sum(); num += (aw & Pn["state"][:, a:b + 1].all(1)).sum()
    return num / max(den, 1.0)

def project(X, Pn, f, form, end, haz, carry, suspend_from="2027-04-01", count=("2027-11-01", "2028-03-31"), scen=None):
    """A two-state chain per bay and support point over the days after the records, on each pair of recorded summers:
    expected trips in the counting window with the clause kept (EK) and with no job started from suspend_from (ES)."""
    n = X.n; idx = np.arange(TR, TALL); ts = di(suspend_from); c0, c1 = di(count[0]), di(count[1])
    scen = SCEN if scen is None else scen
    hot = np.flatnonzero(HOT[idx]); bays = np.arange(n); off = f["off"]; Q = len(off); post = f["post"]
    cm = haz[MONTH[idx] - 1]
    surv = np.ones(len(hot))
    for j in range(len(hot)):
        a = hot[j - 1] + 1 if j else 0
        surv[j] = np.prod(1 - cm[a:hot[j] + 1]) if hot[j] - a < 60 else carry
    def hz(y):
        src = scenario_days(idx[hot], y, y)
        p0 = np.empty((n, Q, len(hot))); p1 = np.empty((n, Q, len(hot)))
        for k in range(len(hot)):
            for s_, out in ((0.0, p0), (1.0, p1)):
                out[:, :, k] = link_p((feats(X, bays, np.full(n, src[k]), np.full(n, s_), Pn["s0"], form) @ f["beta"])[:, None] + off[None, :], f["link"])
        return p0, p1
    H = {y: hz(y) for y in scen}
    t_hot = idx[hot]; sy = SUMYR[t_hot]; first = np.flatnonzero(sy == 2026); second = np.flatnonzero(sy == 2027)
    pre = first[t_hot[first] < ts]; post_ = first[t_hot[first] >= ts]; cnt = (t_hot >= c0) & (t_hot <= c1)
    EK = np.zeros(n); ES = np.zeros(n); AW = np.zeros(n)
    s_end = np.repeat(end["state"].astype(float)[:, None], Q, 1)
    for y1 in scen:
        p0, p1 = H[y1]; pi = s_end.copy()
        for k in pre:
            pi = pi * surv[k]; pi = pi + (1 - pi) * p0[:, :, k]
        AW += (post * pi).sum(1)
        for y2 in scen:
            q0, q1 = H[y2]; pk = pi.copy(); ps = pi.copy(); nk = np.zeros((n, Q)); ns = np.zeros((n, Q))
            for k in np.concatenate([post_, second]):
                a0, a1 = (p0[:, :, k], p1[:, :, k]) if sy[k] == 2026 else (q0[:, :, k], q1[:, :, k])
                pk = pk * surv[k]
                if cnt[k]:
                    nk += (1 - pk) * a0 + pk * a1; ns += (1 - ps) * a0 + ps * a1
                pk = pk + (1 - pk) * a0; ps = ps + (1 - ps) * a0
            EK += (post * nk).sum(1); ES += (post * ns).sum(1)
    m = len(scen) ** 2
    return dict(EK=EK / m, ES=ES / m, awaiting=AW / len(scen))

def within_bay(X, Pn, f_pool, form):
    """A level for every bay in place of a distribution over bays: the wait's rate ratio from the within-bay score, each
    bay's exposure weighted by the pooled fit's weather terms. Returns the share owed and each bay's own rate ratio."""
    Xm = feats(X, Pn["bay"], Pn["day"], np.zeros(len(Pn["bay"])), Pn["s0"], form)
    eta = Xm @ f_pool["beta"]; h = np.exp(eta) if f_pool["link"] != "probit" else ndtr(eta)
    s = Pn["s"] > 0; y = Pn["y"] > 0; nb = X.n
    E1 = np.bincount(Pn["bay"], h * s, nb); E0 = np.bincount(Pn["bay"], h * ~s, nb)
    W = np.bincount(Pn["bay"], y & s, nb).astype(float); N = np.bincount(Pn["bay"], y, nb).astype(float)
    use = (N > 0) & (E1 > 0); lo, hi = -3.0, 5.0
    for _ in range(60):
        b = 0.5 * (lo + hi); sc = (W[use] - N[use] * np.exp(b) * E1[use] / (E0[use] + np.exp(b) * E1[use])).sum()
        lo, hi = (b, hi) if sc > 0 else (lo, b)
    return 1 - np.exp(-b), np.exp(b)

# ---------------------------------------------------------------------------------------------- 3. step 3
# How supply came back. A trip opens the unit's 11 kV incomer. At a site with two or three units the bus-tie changeover
# scheme closes within seconds when it works; when it is slow the control room closes the tie by hand, and when it
# fails a crew attends; if the remaining units cannot carry the section, feeders wait for the tripped unit. At a
# single-unit site each feeder comes back through its own tie (a remote switch, a switch a crew must drive to, or
# none). The outage ticket is opened at the trip and closed when the unit is back on load and the job is signed off.

def restoration(X, rec, jb):
    g = rs(X.seed, 7); b = X.F["bays"]; site = X.F["site"]; n = X.n
    bays_at = {s: np.flatnonzero(b.site.values == s) for s in range(X.F["n_sub"])}
    trips = []
    for bay, day in zip(rec.bay.values, rec.day.values):
        s = int(b.site[bay]); sh = X.F["shares"][bay]; k = len(sh); L = float(X.K[bay, day] * b.rated_mw[bay])
        ret = g.uniform(70, 240)                             # minutes until the unit is cooled, inspected and back on load
        if b.nb[bay] >= 2:
            sis = [j for j in bays_at[s] if j != bay]
            spare = sum(max(1.5 * b.rated_mw[j] - X.K[j, day] * b.rated_mw[j], 0.0) for j in sis)   # two-hour emergency rating
            u = g.random(); pok = site["p_ok"][s]
            if u < pok: d_all = g.uniform(5, 42) / 60.0      # the scheme closes the tie in seconds
            elif u < pok + 0.6 * (1 - pok): d_all = g.uniform(2, 14)
            else: d_all = site["remote"][s] * g.uniform(0.8, 1.3) + g.uniform(8, 25)
            dur = np.full(k, d_all); left = L
            for f in np.argsort(-sh):                        # what the sisters cannot carry waits for the unit
                if left <= spare + 1e-9: break
                dur[f] = ret; left -= sh[f] * L
        else:
            dur = np.empty(k)
            for f in range(k):
                tie = X.F["ties"][bay][f]
                dur[f] = g.uniform(4, 18) if tie == "remote" else (site["remote"][s] * g.uniform(0.8, 1.3) + g.uniform(8, 25) if tie == "manual" else ret)
        close = ret + g.uniform(10, 90) + (g.uniform(11, 20) * 60 if g.random() < 0.30 else 0.0)   # sign-off, sometimes next morning
        trips.append(dict(bay=int(bay), day=int(day), L=L, sh=sh, dur=dur, ticket_min=close, minute=int(g.integers(13 * 60, 19 * 60))))
    jobs = []
    for bay, st, dn in zip(jb.bay.values, jb.start.values, jb.done.values):
        if dn < TA: continue
        s = int(b.site[bay]); sh = X.F["shares"][bay]; k = len(sh); L = float(0.85 * X.K[bay, st] * b.rated_mw[bay])
        ep = np.zeros((2, k))                                # switching out at the start, back at the end
        if b.nb[bay] >= 2:
            if g.random() < 0.08: ep[int(g.integers(0, 2)), int(g.integers(0, k))] = g.uniform(1.5, 4.0)
        else:
            for f in range(k):
                tie = X.F["ties"][bay][f]
                ep[:, f] = (g.uniform(5, 20, 2) if tie != "none" else g.uniform(160, 420, 2))  # a tie: dead while the open point is moved; no tie: off while a mobile generator is rigged or struck
        jobs.append(dict(bay=int(bay), start=int(st), done=int(dn), L=L, sh=sh, ep=ep, ticket_min=float((dn - st + 1) * 24 * 60 - g.uniform(600, 900)),
                         minute=int(g.integers(7 * 60 + 30, 10 * 60))))
    return trips, jobs

def supply_lost(trips, jobs, rule="definition", round_s=1.0, load="trip", multi=None):
    """MWh lost per trip and per reconditioning shutdown.
    definition: feeder by feeder, an interruption is a loss of supply of one minute or longer (the filed definition).
    headline:   the ticket's load times the time the ticket was open.
    last_back:  the ticket's load until the last feeder was back, when that is a minute or longer.
    site_type:  the definition at single-unit sites, nothing at sites with a changeover scheme."""
    def lf(ev):
        return ev["L"] if load == "trip" else (round(ev["L"], 1) if load == "ticket" else 0.985 * ev["L"])
    def rd(x):
        return np.round(np.asarray(x) * 60.0 / round_s) * round_s / 60.0
    et = np.zeros(len(trips)); sus = np.zeros(len(trips), bool)
    for i, ev in enumerate(trips):
        d = rd(ev["dur"])
        if rule == "headline": et[i] = lf(ev) * ev["ticket_min"] / 60.0; sus[i] = True
        elif rule == "last_back": m = d.max(); et[i] = lf(ev) * m / 60.0 if m >= 1.0 else 0.0; sus[i] = m >= 1.0
        else:
            if rule == "site_type" and multi[ev["bay"]]: continue
            ok = d >= 1.0; et[i] = (ev["sh"][ok] * lf(ev) * d[ok]).sum() / 60.0; sus[i] = ok.any()
    ej = np.zeros(len(jobs))
    for i, ev in enumerate(jobs):
        d = rd(ev["ep"])
        if rule == "headline": ej[i] = lf(ev) * ev["ticket_min"] / 60.0
        elif rule == "last_back": m = d.max(1); ej[i] = lf(ev) * m[m >= 1.0].sum() / 60.0
        else:
            if rule == "site_type" and multi[ev["bay"]]: continue
            ok = d >= 1.0; ej[i] = (np.broadcast_to(ev["sh"], d.shape)[ok] * lf(ev) * d[ok]).sum() / 60.0
    return et, sus, ej

def step3(X, trips, jobs, **kw):
    n = X.n; et, sus, ej = supply_lost(trips, jobs, multi=(X.F["bays"].nb.values >= 2), **kw)
    tb = np.array([ev["bay"] for ev in trips]); cnt = np.bincount(tb, minlength=n)
    e_bay = np.bincount(tb, et, n) / np.maximum(cnt, 1)
    return dict(e_bay=e_bay, e_trip=float(et.mean()), e_shut=float(ej.mean()), sustained=float(sus.mean()), et=et, ej=ej)

# ---------------------------------------------------------------------------------------------- 4. step 2
# The load feed is keyed by the control system's point for the unit's 11 kV incomer, never by equipment number. Under
# the CG2 master station a point was a bare number; a site moved to the new front end in that year's migration batch
# got fresh numbers, and released numbers went back to the pool for the next batch. When a switchboard is rebuilt the
# incomer cubicles are relabelled and the two units' points change places. CanterGrid (1 April 2024) gave every point a
# station name, with a one-to-one crosswalk from the number it held that day.

def naming(X, stream=0):
    g = rs(X.seed, 9, stream); b = X.F["bays"]; n = X.n; n_sub = X.F["n_sub"]
    bays_at = {s: np.flatnonzero(b.site.values == s) for s in range(n_sub)}
    cur = g.permutation(np.arange(4100, 4100 + n + 70))[:n].astype(np.int64)
    label = b.pos.values.copy(); nxt = int(cur.max()) + 1
    events = []; migrated = set(); station_breaks = {s: [] for s in range(n_sub)}
    vis = np.ones((n, TR), bool)
    for y in range(2019, 2024):                              # the yearly migration batch, late winter to spring
        d = di("%d-08-01" % y) + int(g.integers(0, 80))
        pool = [s for s in range(n_sub) if s not in migrated]
        sites = g.choice(pool, size=int(g.integers(13, 18)), replace=False)
        events.append((d, "migration", [int(s) for s in sites])); migrated |= set(int(s) for s in sites)
    two = [s for s in range(n_sub) if len(bays_at[s]) == 2]
    for s in g.choice(two, size=min(len(two), int(g.poisson(3.2 * 7.5))), replace=False):   # board rebuilds, either era
        events.append((int(g.integers(TA + 60, TR - 150)), "rebuild", [int(s)]))
    events.append((TC, "cutover", []))
    events.sort(key=lambda e: (e[0], e[1]))
    code = np.zeros((n, TR), np.int64); last = np.zeros(n, int); free = []; crosswalk = {}
    def close(bay, d):
        code[bay, last[bay]:d] = cur[bay]; last[bay] = d
    for d, kind, sites in events:
        if kind == "migration":
            avail = sorted(num for num, fd in free if fd <= d - 60)
            for s in sites:
                g1 = int(g.integers(0, 21)); g2 = int(g.integers(0, 26))   # the site's telemetry is off around its commissioning
                for bay in bays_at[s]:
                    close(bay, d); free.append((int(cur[bay]), d))
                    if avail: new = avail.pop(0); free = [(a, fd) for a, fd in free if a != new]
                    else: new = nxt; nxt += 1
                    cur[bay] = new; vis[bay, max(d - g1, 0):d + g2] = False
                station_breaks[s].append((d, "migration"))
        elif kind == "rebuild":
            a, c = bays_at[sites[0]]; close(a, d); close(c, d)
            cur[a], cur[c] = cur[c], cur[a]; label[a], label[c] = label[c], label[a]
            g1 = int(g.integers(2, 9)); vis[a, d - g1:d] = False; vis[c, d - g1:d] = False
            station_breaks[sites[0]].append((d, "rebuild"))
        else:
            for bay in range(n):
                close(bay, d); gc = 100000 + int(b.site[bay]) * 10 + int(label[bay]); crosswalk[gc] = int(cur[bay]); cur[bay] = gc
    for bay in range(n): close(bay, TR)
    return dict(code=code, vis=vis, crosswalk=crosswalk, breaks=station_breaks, events=events)

def load_feed(X, N, Pn):
    """The feed's lines, by point: a daily peak in MW for every day the point reported."""
    b = X.F["bays"]; n = X.n
    mw = X.K * b.rated_mw.values[:, None]
    seen = N["vis"] & Pn["ins"]; seen[:, :TA] = False
    codes = np.unique(N["code"][:, TA:]); idx = {int(c): i for i, c in enumerate(codes)}
    series = np.full((len(codes), TR), np.nan); holder = np.full((len(codes), TR), -1, int)
    for bay in range(n):
        ci = np.array([idx[int(c)] for c in N["code"][bay, TA:]]); t = np.arange(TA, TR)
        holder[ci, t] = bay
        m = seen[bay, TA:]; series[ci[m], t[m]] = mw[bay, TA:][m]
    return dict(series=series, holder=holder, idx=idx, mw=mw, seen=seen)

def anchors(X, rec, jb, stream=0):
    """Events both systems saw: a unit taken out or tripping is a work order against the equipment number and an incomer
    breaker operation against the point, at the same minute. Returns each bay's (day, minute) list."""
    g = rs(X.seed, 10, stream); n = X.n; out = [[] for _ in range(n)]
    for bay in range(n):
        for y in range(2019, 2027):                          # the yearly service outage, in the cooler months
            d = di("%d-04-08" % y) + int(g.integers(0, 170))
            while not WORKDAY[d]: d += 1
            if d < TR: out[bay].append((d, int(g.integers(7 * 60 + 30, 15 * 60)), "service"))
    for bay, day in zip(rec.bay.values, rec.day.values): out[int(bay)].append((int(day), int(g.integers(13 * 60, 19 * 60)), "trip"))
    for bay, st in zip(jb.bay.values, jb.start.values):
        if st >= TA: out[int(bay)].append((int(st), int(g.integers(7 * 60 + 30, 10 * 60)), "job"))
    return out

def link_exact(X, N, Fd):
    """Today's point name and the number the crosswalk gives it, taken as the unit's history."""
    n = X.n; S = np.full((n, TR), np.nan)
    for bay in range(n):
        gc = int(N["code"][bay, TR - 1]); pre = N["crosswalk"][gc]
        S[bay, TC:] = Fd["series"][Fd["idx"][gc], TC:]
        if pre in Fd["idx"]: S[bay, :TC] = Fd["series"][Fd["idx"][pre], :TC]
    return S

def link_events(X, N, Fd, anc, use=("service", "trip", "job"), rule="first"):
    """Between the dated changes at its station a unit's point is the one whose breaker operated at the minutes its own
    work orders record. A stretch with no such event is left out. use: which work orders count; rule: the first such
    event in the stretch, the point most of them name, or only where all of them name one point."""
    n = X.n; b = X.F["bays"]; S = np.full((n, TR), np.nan); unresolved = 0
    soe = {}
    for bay in range(n):
        for d, m, _ in anc[bay]: soe.setdefault((d, m), []).append(int(N["code"][bay, d]))
    for bay in range(n):
        cuts = sorted(set([TA, TR, TC] + [d for d, _ in N["breaks"][int(b.site[bay])]]))
        for a, c in zip(cuts[:-1], cuts[1:]):
            got = [soe[(d, m)][0] for d, m, kd in anc[bay] if a <= d < c and kd in use and len(soe[(d, m)]) == 1]
            if not got: unresolved += 1; continue
            if rule == "first": pt = got[0]
            elif rule == "most": vals, cts = np.unique(got, return_counts=True); pt = int(vals[np.argmax(cts)])
            else:
                if len(set(got)) > 1: unresolved += 1; continue
                pt = got[0]
            S[bay, a:c] = Fd["series"][Fd["idx"][pt], a:c]
    return S, unresolved

def link_chain(X, N, Fd, tol=0.10, M=14, adjust=True):
    """Value and time: from today's point back, at each dated change take the series that ended there whose level is
    closest to the level the unit's series starts at (within tol, in logs), optionally after scaling by how the rest of
    the fleet moved across the gap; at a rebuild, take the sister's series when it fits better."""
    n = X.n; b = X.F["bays"]; S = np.full((n, TR), np.nan); ser = Fd["series"]; idx = Fd["idx"]
    first = np.array([np.flatnonzero(~np.isnan(r))[0] if (~np.isnan(r)).any() else TR for r in ser])
    lastv = np.array([np.flatnonzero(~np.isnan(r))[-1] if (~np.isnan(r)).any() else -1 for r in ser])
    fleet = np.nanmedian(ser, axis=0)
    def level(ci, a, c):
        v = ser[ci, max(a, 0):max(c, 0)]; v = v[~np.isnan(v)]
        return np.median(v) if len(v) >= 3 else np.nan
    def level_after(ci, d):                                  # the first M days the point reported after the change
        t = d + np.flatnonzero(~np.isnan(ser[ci, d:d + 75]))[:M]
        return (np.median(ser[ci, t]), int(t[0]), int(t[-1]) + 1) if len(t) >= 3 else (np.nan, d, d + M)
    def fl(a, c):
        v = fleet[max(a, 0):max(c, 0)]; v = v[~np.isnan(v)]
        return np.median(v) if len(v) else np.nan
    for bay in range(n):
        ci = idx[int(N["code"][bay, TR - 1])]; end = TR
        brk = sorted([d for d, _ in N["breaks"][int(b.site[bay])]] + [TC], reverse=True); kinds = dict(N["breaks"][int(b.site[bay])])
        for d in brk:
            S[bay, d:end] = ser[ci, d:end]; end = d
            if d == TC:
                pre = N["crosswalk"][int(N["code"][bay, TR - 1])] if ci == idx[int(N["code"][bay, TR - 1])] else None
                gc = [k for k, v in idx.items() if v == ci][0]; pre = N["crosswalk"].get(gc)
                if pre is None or pre not in idx: ci = None; break
                ci = idx[pre]; continue
            new, t0, t1 = level_after(ci, d)
            if kinds[d] == "rebuild":
                sis = [j for j in np.flatnonzero(b.site.values == b.site[bay]) if j != bay][0]
                cj = idx[int(N["code"][sis, d])] if True else None   # the other point at the station on that day
                own = level(ci, d - 10 - M, d - 9); oth = level(cj, d - 10 - M, d - 9)
                if np.isnan(new) or np.isnan(own) or np.isnan(oth): continue
                if abs(np.log(new / oth)) + 0.02 < abs(np.log(new / own)): ci = cj
                continue
            # a migration: the series that stopped in the weeks before
            cand = np.flatnonzero((lastv >= d - 45) & (lastv < d + 1) & (first < d - 45))
            if np.isnan(new) or not len(cand): ci = None; break
            best, bd = None, np.inf
            for c in cand:
                old = level(c, lastv[c] - M + 1, lastv[c] + 1)
                if np.isnan(old): continue
                r = fl(t0, t1) / fl(lastv[c] - M + 1, lastv[c] + 1) if adjust else 1.0
                dist = abs(np.log(new / (old * r)))
                if dist < bd: best, bd = c, dist
            if best is None or bd > tol: ci = None; break
            ci = best
        if ci is not None: S[bay, TA:end] = ser[ci, TA:end]
    return S

def summer_peaks(X, S):
    """Each unit's settled summer peak as a share of its MW rating, by recorded summer (nan where no line)."""
    b = X.F["bays"]; out = np.full((X.n, len(SUMMERS)), np.nan)
    for j, y in enumerate(SUMMERS):
        d = np.flatnonzero((SUMYR[:TR] == y) & SUMMER[:TR]); v = S[:, d]
        ok = (~np.isnan(v)).sum(1) >= 30
        out[ok, j] = np.nanmax(v[ok], axis=1) / b.rated_mw.values[ok]
    return out

def capacity_case(pk):
    return (np.nan_to_num(pk, nan=0.0) >= CAP_SHARE).sum(1) >= CAP_SUMMERS

# ---------------------------------------------------------------------------------------------- 5. the whole analysis
BATTERY = [  # (label, covariate form, link, bay-effect distribution, completion hazard) : defensible rebuilds of step 1
    ("probit, normal bay effect", "sq", "probit", None, "month"),
    ("logit, normal bay effect", "sq", "logit", None, "month"),
    ("complementary log-log, normal", "sq", "cloglog", None, "month"),
    ("probit, four support points", "sq", "probit", 4, "month"),
    ("logit, four support points", "sq", "logit", 4, "month"),
    ("probit, linear temperature", "lin", "probit", None, "month"),
    ("probit, cubic temperature", "cube", "probit", None, "month"),
    ("probit, region terms", "region", "probit", None, "month"),
    ("probit, unit age and site type", "attrs", "probit", None, "month"),
    ("probit, yesterday's temperature", "lag", "probit", None, "month"),
    ("probit, no wind term", "nowind", "probit", None, "month"),
    ("probit, summer terms", "year", "probit", None, "month"),
    ("probit, flat completion rate", "sq", "probit", None, "flat"),
    ("logit, flat completion rate", "sq", "logit", None, "flat"),
]

def raw_rates(X, rec, Pn):
    """Each bay's own record: summer trips per summer, all of them, and those taken while not awaiting per summer of
    exposure not awaiting."""
    n = X.n; d = rec.day.values; sm = SUMMER[d] & (SUMYR[d] >= 2019) & (SUMYR[d] <= 2025)
    allr = np.bincount(rec.bay.values[sm], minlength=n) / 7.0
    days = np.flatnonzero(SUMMER[:TR] & (SUMYR[:TR] >= 2019) & (SUMYR[:TR] <= 2025))
    free = (~Pn["state"][:, days] & Pn["ins"][:, days]).sum(1) / 151.0
    notw = np.bincount(rec.bay.values[sm & ~rec.waiting.values], minlength=n) / np.maximum(free, 0.5)
    return allr, notw

def combine(rate, cap, e_bay, cand, prevented, e_trip, e_shut, jobs_year, k=K_UNITS):
    """The decision's two parts from the three steps' results: the clause's margin in MWh a year (supply the clause
    prevents less supply its own shutdowns interrupt), and the k eligible candidate bays expected to lose the most."""
    score = rate * e_bay * cand * ~cap
    order = np.argsort(-score, kind="stable"); top = order[:k]
    cut = 0.5 * (score[order[k - 1]] + score[order[k]])
    return dict(margin=float(prevented * e_trip - jobs_year * e_shut), score=score, list=sorted(int(i) for i in top), cut=float(cut))

def step2(A, stream=NAME_DRAW):
    X = A['X']; rec = A['rec']; jb = A['jb']; Pn = A['Pn']; n = X.n; b = X.F['bays']
    # ---- step 2
    N = naming(X, stream); Fd = load_feed(X, N, Pn); anc = anchors(X, rec, jb, stream); A["N"] = N; A["Fd"] = Fd
    S2 = {}
    def pack(S): pk = summer_peaks(X, S); return dict(pk=pk, cap=capacity_case(pk), top=np.nanmax(np.where(np.isnan(pk), -1.0, pk), axis=1))
    S2["truth"] = pack(np.where(Fd["seen"], Fd["mw"], np.nan))
    Sg, unres = link_events(X, N, Fd, anc); S2["events"] = pack(Sg); A["unresolved"] = unres
    S2["variants"] = []                                    # twelve rebuilds of the event link: which work orders count, and how they are read
    for use in (("service", "trip", "job"), ("service", "trip"), ("service", "job"), ("service",)):
        for rule in ("first", "most", "all"): S2["variants"].append(dict(pack(link_events(X, N, Fd, anc, use, rule)[0]), label="%s; %s" % ("+".join(use), rule)))
    Se = link_exact(X, N, Fd); S2["exact"] = pack(Se)
    last_change = np.array([max([TA] + [dd_ for dd_, _ in N["breaks"][int(s)]]) for s in b.site.values])
    St = Se.copy()
    for bay in range(n): St[bay, :last_change[bay]] = np.nan
    S2["truncate"] = pack(St)                                # the crosswalk applied, history before the station's last dated change dropped
    Sp = Se.copy(); Sp[:, :TC] = np.nan; S2["post"] = pack(Sp)                 # only lines under today's names
    S2["chain"] = {}
    for tol in (0.05, 0.10, 0.20, 9.9):
        for M in (7, 21):
            for adj in (True, False): S2["chain"][(tol, M, adj)] = pack(link_chain(X, N, Fd, tol=tol, M=M, adjust=adj))
    A["S2"] = S2; A["last_change"] = last_change; A["stream"] = stream
    return A

def analyse(seed, stream=NAME_DRAW, battery=True, R=147, verbose=False):
    X = World(seed); tr, jb, end = X.run(); rec = tr[tr.day >= TA].reset_index(drop=True); n = X.n; b = X.F["bays"]
    cnt = np.bincount(rec.bay, minlength=n); cand = cnt >= CAND_MIN
    A = dict(X=X, rec=rec, jb=jb, end=end, cand=cand, cnt=cnt)
    # ---- the process's own answers
    ww = rec[rec.waiting]; hs = X.HS[ww.bay.values, ww.day.values]
    still = (hs >= X.TRIP) & (X.U[ww.bay.values, ww.day.values] < X.pfail(hs, X.busy[ww.bay.values, ww.day.values]))
    tr0 = X.run(d_oil=0.0)[0]; key0 = set(zip(tr0.bay, tr0.day))
    A["wait_trips"] = len(ww); A["share_truth"] = float(1 - still.mean())
    A["share_rerun"] = float(np.mean([(p, q) not in key0 for p, q in zip(ww.bay, ww.day)]))
    fw = X.forward(end, R=R); dd = (fw["S"] - fw["K"]).sum(1)
    A["prev_truth"] = float(dd.mean()); A["prev_se"] = float(dd.std() / np.sqrt(R)); A["rate_truth"] = fw["K"].mean(0); A["jobs_truth"] = float(fw["jobsK"].mean())
    A["jobs_year"] = float((jb.start >= TA).sum() / ((TR - TA) / 365.25))
    # ---- step 1
    Pn = panel(X, rec, jb, end); A["Pn"] = Pn; carry = winter_carry(Pn); hz = {k: completion_hazard(Pn, jb, k) for k in ("month", "flat")}
    S1 = {}
    def run_fit(form, link, mass, hazk, pooled=False):
        Xm = feats(X, Pn["bay"], Pn["day"], Pn["s"], Pn["s0"], form)
        f = fit(Xm, Pn["y"], Pn["bay"], n, link=link, pooled=pooled, mass=mass)
        pr = project(X, Pn, f, form, end, hz[hazk], carry)
        return dict(share=share_owed(X, Pn, f, form), prevented=float((pr["ES"] - pr["EK"]).sum()), rate=pr["EK"], fit=f, form=form, ll=f["ll"])
    cache = {}
    for lab, form, link, mass, hazk in (BATTERY if battery else BATTERY[:2]):
        key = (form, link, mass)
        if key not in cache: cache[key] = run_fit(form, link, mass, hazk)
        if hazk == "month": S1[lab] = cache[key]
        else:
            pr = project(X, Pn, cache[key]["fit"], form, end, hz[hazk], carry)
            S1[lab] = dict(cache[key], prevented=float((pr["ES"] - pr["EK"]).sum()), rate=pr["EK"])
    A["S1"] = S1; A["s1_gold"] = S1[BATTERY[0][0]]
    A["s1_pool"] = run_fit("sq", "logit", None, "month", pooled=True)
    A["s1_rig"] = run_fit("attrs", "logit", None, "month", pooled=True) if battery else A["s1_pool"]
    allr, notw = raw_rates(X, rec, Pn); A["raw_all"] = allr; A["raw_notw"] = notw
    wb_share, wb_hr = within_bay(X, Pn, A["s1_pool"]["fit"], "sq")
    wb_prev = float(((1 - np.exp(-notw)) * notw * (wb_hr - 1) * (1 - carry)).sum())
    A["s1_within"] = dict(share=wb_share, prevented=wb_prev, rate=notw)
    d = rec.day.values; sm = SUMMER[d] & (SUMYR[d] >= 2019) & (SUMYR[d] <= 2025)
    A["s1_cut"] = dict(share=1.0, prevented=float((sm & rec.waiting.values).sum() / 7.0), rate=notw)      # every trip while awaiting put down to the wait
    A["s1_gen"] = dict(share=A["s1_pool"]["share"], prevented=A["s1_pool"]["prevented"], rate=notw)
    A["s1_over"] = dict(share=0.0, prevented=0.0, rate=allr)
    # a check no file states: bays restored before a summer, tripped the summer before; trips in that summer, observed and implied
    obs = 0.0; imp = {k: 0.0 for k in ("gold", "pool", "rig")}; nbs = 0
    for y in SCEN[1:]:
        d0 = di("%d-11-01" % y); prevs = np.flatnonzero((SUMYR[:TR] == y - 1) & SUMMER[:TR]); days = np.flatnonzero((SUMYR[:TR] == y) & SUMMER[:TR])
        sel = np.flatnonzero((Pn["ymat"][:, prevs].sum(1) >= 1) & ~Pn["state"][:, d0])
        if not len(sel): continue
        nbs += len(sel); obs += Pn["ymat"][np.ix_(sel, days)].sum()
        for k_, ff in (("gold", A["s1_gold"]), ("pool", A["s1_pool"]), ("rig", A["s1_rig"])):
            f = ff["fit"]
            for dday in days:
                m = Pn["ins"][sel, dday]
                e = (feats(X, sel[m], np.full(m.sum(), dday), Pn["state"][sel[m], dday].astype(float), Pn["s0"], ff["form"]) @ f["beta"])[:, None] + f["off"][None, :]
                imp[k_] += (f["post"][sel[m]] * link_p(e, f["link"])).sum()
    A["recur"] = dict(n=nbs, observed=obs / max(nbs, 1), **{k_: v / max(nbs, 1) for k_, v in imp.items()})
    # ---- step 3
    trips, jobs = restoration(X, rec, jb); A["trips"] = trips; A["jobs"] = jobs
    S3 = {"definition": step3(X, trips, jobs), "headline": step3(X, trips, jobs, rule="headline"),
          "last_back": step3(X, trips, jobs, rule="last_back"), "site_type": step3(X, trips, jobs, rule="site_type")}
    S3["truth"] = step3(X, trips, jobs, round_s=1e-6)
    S3["family"] = [step3(X, trips, jobs, round_s=r_, load=l_) for r_ in (1.0, 2.0, 5.0, 10.0) for l_ in ("trip", "ticket", "half")] + \
                   [step3(X, trips, jobs, round_s=0.5), step3(X, trips, jobs, round_s=3.0, load="ticket")]
    for cutm in (1, 5, 15):                                  # tickets with supply back inside the cut dropped, the rest at ticket duration
        et, sus, ej = supply_lost(trips, jobs, rule="headline"); et2, sus2, ej2 = supply_lost(trips, jobs, rule="last_back")
        mx = np.array([ev["dur"].max() for ev in trips]); keep = mx >= cutm; tb = np.array([ev["bay"] for ev in trips])
        et = et * keep
        S3["cut%d" % cutm] = dict(e_bay=np.bincount(tb, et, n) / np.maximum(np.bincount(tb, minlength=n), 1), e_trip=float(et.mean()), e_shut=float(ej.mean()), sustained=float(keep.mean()))
    A["S3"] = S3
    step2(A, stream)
    return A

# ---------------------------------------------------------------------------------------------- 6. the proof
def need(ok, what):
    if not ok:
        print("GATE FAIL  " + what); sys.exit(1)

def build():
    A = analyse(SEED); X = A["X"]; b = X.F["bays"]; n = X.n; k = K_UNITS; cand = A["cand"]; J = A["jobs_year"]
    S1 = A["S1"]; S2 = A["S2"]; S3 = A["S3"]; labels = [v[0] for v in BATTERY]; rec = A["rec"]
    name = lambda i: "bay %d (site %d, unit %d of %d, %g MVA)" % (i, b.site[i], b.pos[i], b.nb[i], b.mva[i])
    years = (TR - TA) / 365.25

    # ---- each step's readings
    R1 = dict(golden=A["s1_gold"], pooled=A["s1_pool"], rigorous=A["s1_rig"], within=A["s1_within"], over=A["s1_over"], cutoff=A["s1_cut"], generous=A["s1_gen"])
    grid = list(S2["chain"])                                 # the value-and-time match over its whole setting grid
    mid = (0.1, 21, True)                                    # its middle setting, the one the strong routes are priced on
    R2 = dict(golden=S2["events"], exact=S2["exact"], truncate=S2["truncate"], post=S2["post"], chain=S2["chain"][mid])
    R3 = dict(golden=S3["definition"], headline=S3["headline"], last_back=S3["last_back"], site_type=S3["site_type"], cut1=S3["cut1"], cut5=S3["cut5"], cut15=S3["cut15"])
    def decide(a, c2, c): return combine(a["rate"], c2["cap"], c["e_bay"], cand, a["prevented"], c["e_trip"], c["e_shut"], J, k)
    G = decide(R1["golden"], R2["golden"], R3["golden"])
    T = combine(A["rate_truth"], S2["truth"]["cap"], S3["truth"]["e_bay"], cand, A["prev_truth"], S3["truth"]["e_trip"], S3["truth"]["e_shut"], A["jobs_truth"], k)
    LAT = {"S1": decide(R1["pooled"], R2["golden"], R3["golden"]), "S2": decide(R1["golden"], R2["exact"], R3["golden"]),
           "S3": decide(R1["golden"], R2["golden"], R3["headline"]), "S1+S2": decide(R1["pooled"], R2["exact"], R3["golden"]),
           "S1+S3": decide(R1["pooled"], R2["golden"], R3["headline"]), "S2+S3": decide(R1["golden"], R2["exact"], R3["headline"]),
           "S1+S2+S3": decide(R1["pooled"], R2["exact"], R3["headline"])}
    RIG = decide(R1["rigorous"], R2["truncate"], R3["last_back"])     # the standard design: every attribute in the model, only the history whose identity is certain
    RIGC = {g_: decide(R1["rigorous"], S2["chain"][g_], R3["last_back"]) for g_ in grid}   # the same with the continuity match for step 2
    GEN = {g_: decide(R1["generous"], S2["chain"][g_], R3["last_back"]) for g_ in grid}
    CUT = {c_: decide(R1["cutoff"], R2["truncate"], R3["cut%d" % c_]) for c_ in (1, 5, 15)}
    OVER = {"S1": decide(R1["over"], R2["golden"], R3["golden"]), "S2": decide(R1["golden"], R2["post"], R3["golden"]), "S3": decide(R1["golden"], R2["golden"], R3["site_type"])}
    OFS = {"S1": decide(R1["within"], R2["golden"], R3["golden"]), "S2": decide(R1["golden"], R2["truncate"], R3["golden"]), "S3": decide(R1["golden"], R2["golden"], R3["last_back"])}
    CHAIN = {g_: decide(R1["golden"], S2["chain"][g_], R3["golden"]) for g_ in grid}
    FAM = [decide(S1[labels[i]], S2["variants"][i % len(S2["variants"])], S3["family"][i]) for i in range(len(labels))]

    # ---- the members of the call: the clause, the list as a whole, and the bay the count step brings back
    gl = set(G["list"]); refl = LAT["S1+S2+S3"]
    zs = [i for i in G["list"] if i not in LAT["S3"]["list"] and i not in refl["list"] and i not in RIG["list"]]
    need(len(zs) >= 1, "no listed bay is lost by the headline energy alone, by the reflex route and by the rigorous route")
    Z = min(zs, key=lambda i: LAT["S3"]["score"][i] - LAT["S3"]["cut"]); zn = "bay_%d" % Z
    def mem(r): return {"clause": float(r["margin"]), "list": float(len(set(r["list"]) & gl) - (k - 0.5)), zn: float(r["score"][Z] - r["cut"])}
    verdict = lambda r: "stands" if r["margin"] > 0 else "does not stand"
    right = lambda r: r["list"] == G["list"] and verdict(r) == verdict(G)

    # ---- graded figures of step 2: the listed bay the exact-key join rules out, and the ruled-out bay a continuity match lets in
    ps = [i for i in G["list"] if R2["exact"]["cap"][i]]
    qs = [i for i in np.flatnonzero(cand & R2["golden"]["cap"] & ~R2["truncate"]["cap"]) if i in decide(R1["golden"], R2["truncate"], R3["golden"])["list"]]
    need(len(ps) >= 1 and len(qs) >= 1, "the exact-key join rules out no listed bay, or cutting the history lets no ruled-out bay in")
    Pb, Qb = int(ps[0]), int(qs[0])

    # ---- the process's own answers and the binding gate on step 1
    f1 = [S1[l]["share"] for l in labels]; f2 = [S1[l]["prevented"] for l in labels]
    def band(fam, g_): lo, hi = min(fam + [g_]), max(fam + [g_]); return lo - 0.25 * (hi - lo), hi + 0.25 * (hi - lo)
    b1 = band(f1, R1["golden"]["share"]); b2 = band(f2, R1["golden"]["prevented"])
    trips_year = len(rec) / years
    print("WORLD  seed %d, naming draw %d: %d zone substations, %d bays; %d thermal trips on the record (%.1f a year), %d of them while a bay awaited the rig; %d reconditioning jobs started (%.1f a year)" % (
        SEED, NAME_DRAW, X.F["n_sub"], n, len(rec), trips_year, A["wait_trips"], int(round(J * years)), J))
    print("TRUTH  share of waiting-window trips owed to the wait: %.4f by the trip-by-trip counterfactual, %.4f by re-running the world with oil degradation off" % (A["share_truth"], A["share_rerun"]))
    print("TRUTH  trips the clause prevents in summer 2027/28: %.3f (standard error %.3f over the forward replicates); jobs it starts in the year %.2f" % (A["prev_truth"], A["prev_se"], A["jobs_truth"]))
    print("STEP 1 battery (share owed to the wait, trips prevented, clause margin MWh, list):")
    for l, r in zip(labels, FAM):
        print("  %-34s %.4f  %7.3f  %8.1f  %s" % (l, S1[l]["share"], S1[l]["prevented"], r["margin"], "same list" if r["list"] == G["list"] else r["list"]))
    for l, key in (("pooled logit", "pooled"), ("pooled logit, age and site type", "rigorous"), ("bay dummies (within bay)", "within"), ("every waiting trip owed", "cutoff"), ("no waiting effect", "over")):
        print("  %-34s %.4f  %7.3f" % (l, R1[key]["share"], R1[key]["prevented"]))
    print("GATE   step 1 bands from the battery: share [%.4f, %.4f], prevented [%.3f, %.3f]; process truth %.4f and %.3f; golden %.4f and %.3f" % (b1 + b2 + (A["share_rerun"], A["prev_truth"], R1["golden"]["share"], R1["golden"]["prevented"])))
    need(25 <= trips_year <= 60, "the record does not hold a few dozen trips a year (%.1f)" % trips_year)
    need(abs(A["share_truth"] - A["share_rerun"]) < 1e-9, "the re-run and the trip-by-trip counterfactual disagree")
    need(b1[0] <= A["share_rerun"] <= b1[1], "the process truth of the share (%.4f) is outside the method's band" % A["share_rerun"])
    need(b2[0] <= A["prev_truth"] <= b2[1], "the process truth of the prevented trips (%.3f) is outside the method's band" % A["prev_truth"])
    need(abs(R1["golden"]["share"] - A["share_rerun"]) <= 0.03, "the golden share is more than three points from the process truth")
    need(abs(R1["golden"]["prevented"] / A["prev_truth"] - 1) <= 0.10, "the golden prevented trips are more than a tenth from the process truth")
    need(max(abs(v - A["share_rerun"]) for v in f1) <= 0.06, "a battery variant's share is more than six points from the process truth")
    need(max(abs(v / A["prev_truth"] - 1) for v in f2) <= 0.20, "a battery variant's prevented trips are more than a fifth from the process truth")
    need(min(abs(R1[r_]["share"] - A["share_rerun"]) for r_ in ("pooled", "rigorous", "cutoff", "over")) > 0.15, "a short route's share lands near the process truth")
    print("GATE   held: every one of the %d rebuilds within %.3f of the truth on the share and %.1f per cent on the prevented trips" % (len(labels), max(abs(v - A["share_rerun"]) for v in f1), 100 * max(abs(v / A["prev_truth"] - 1) for v in f2)))

    # ---- the decision, the truth's and the golden's
    print("CALL   golden: the clause %s (prevents %.1f MWh, its shutdowns interrupt %.1f MWh, margin %.1f); units to %s" % (
        verdict(G), R1["golden"]["prevented"] * R3["golden"]["e_trip"], J * R3["golden"]["e_shut"], G["margin"], G["list"]))
    print("CALL   truth:  the clause %s (prevents %.1f MWh, its shutdowns interrupt %.1f MWh, margin %.1f); units to %s" % (
        verdict(T), A["prev_truth"] * S3["truth"]["e_trip"], A["jobs_truth"] * S3["truth"]["e_shut"], T["margin"], T["list"]))
    need(right(T), "the golden does not file the truth's call")
    need(all(right(r) for r in FAM), "a battery variant moves the call")
    sg = np.sort(G["score"])[::-1]; st = np.sort(T["score"])[::-1]
    fam_m = [r["margin"] for r in FAM]; spread_m = max(abs(v - G["margin"]) for v in fam_m)
    print("ROOM   the list's last place over the first bay left out: golden %.2f times, truth %.2f times, least over the battery %.2f; the clause margin %.1f against a battery spread of %.1f (%.1f times)" % (
        sg[k - 1] / sg[k], st[k - 1] / st[k], min(np.sort(r["score"])[::-1][k - 1] / np.sort(r["score"])[::-1][k] for r in FAM), G["margin"], spread_m, abs(G["margin"]) / spread_m))
    need(abs(G["margin"]) >= 2 * spread_m, "the clause margin is within twice the battery's spread")
    print("CANDIDATES  %d bays with %d or more thermal trips; %d are capacity matters (settled summer peak at or above %.0f per cent of rating in a recorded summer); %d eligible for %d units" % (
        cand.sum(), CAND_MIN, (cand & R2["golden"]["cap"]).sum(), 100 * CAP_SHARE, (cand & ~R2["golden"]["cap"]).sum(), k))
    print("  bay                                        trips  peak/rating  capacity  trips/summer (golden, truth)  MWh/trip  MWh/summer (golden, truth)")
    for i in sorted(np.flatnonzero(cand), key=lambda i: -(R1["golden"]["rate"][i] * R3["golden"]["e_bay"][i])):
        print("  %-42s %4d   %.4f      %-8s  %.3f  %.3f                %6.2f    %6.2f  %6.2f %s" % (name(i), A["cnt"][i], R2["golden"]["top"][i], "yes" if R2["golden"]["cap"][i] else "no",
              R1["golden"]["rate"][i], A["rate_truth"][i], R3["golden"]["e_bay"][i], G["score"][i], T["score"][i], "LISTED" if i in gl else ""))
    tops = R2["golden"]["top"]; pot = R1["golden"]["rate"] * R3["golden"]["e_bay"] * cand
    matter = [i for i in np.flatnonzero(cand) if pot[i] >= sg[k - 1]]
    room = min(abs(tops[i] / CAP_SHARE - 1) for i in matter); who = min(matter, key=lambda i: abs(tops[i] / CAP_SHARE - 1))
    print("ROOM   nearest to the capacity line among bays that would be listed if eligible: %s at %.4f of rating (%.2f per cent from the line)" % (name(who), tops[who], 100 * room))
    need(room >= 0.01, "a deciding bay sits within one per cent of the capacity line")
    need((R2["golden"]["cap"] == S2["truth"]["cap"])[cand].all(), "the event link misclasses a candidate")
    need(all(np.allclose(np.nan_to_num(v["top"][cand]), np.nan_to_num(R2["golden"]["top"][cand])) for v in S2["variants"]), "a rebuild of the event link moves a candidate's peak")

    # ---- every route, in full
    print("ROUTES (clause verdict, margin MWh, bays wrongly in or out of the list):")
    rows = [("golden", G), ("truth", T)] + [("lost: " + key, r) for key, r in LAT.items()] + [("rigorous standard", RIG), ("rigorous, continuity match", RIGC[mid]), ("generous", GEN[mid]), ("hedge (the reflex)", refl)] + \
           [("cut-off at %d min" % c_, r) for c_, r in CUT.items()] + [("over-corrected " + s_, r) for s_, r in OVER.items()] + [("one-fact fix " + s_, r) for s_, r in OFS.items()]
    for lab, r in rows:
        print("  %-28s %-15s %10.1f   %s" % (lab, verdict(r), r["margin"], sorted(set(r["list"]) ^ gl) or "list right"))
    for key, r in LAT.items(): need(not right(r), "the call survives with %s lost" % key)
    need(not right(RIG) and not right(refl), "the rigorous or the reflex route lands the call")
    need(all(not right(r) for r in GEN.values()) and all(not right(r) for r in RIGC.values()), "a setting of the generous route lands the call")
    need(all(not right(r) for r in CUT.values()), "a setting of the cut-off route lands the call")
    need(all(not right(r) for r in OVER.values()), "an over-corrected step lands the call")

    # ---- step 2 and step 3 figures on every reading
    def earned(x, g_): return abs(x / g_ - 1) <= 0.03
    print("STEP 2 highest settled summer peak as a share of rating:")
    for i in (Pb, Qb):
        print("  %-42s golden %.4f  truth %.4f  exact-key %.4f  history cut at the last change %.4f  value-and-time %s over its settings  today's names only %.4f" % (
            name(i), R2["golden"]["top"][i], S2["truth"]["top"][i], R2["exact"]["top"][i], R2["truncate"]["top"][i], sorted(set(round(float(S2["chain"][g_]["top"][i]), 4) for g_ in grid)), R2["post"]["top"][i]))
    print("  wrong class on a candidate: exact-key %d, history cut %d, value-and-time %d to %d over its %d settings, today's names only %d; stretches the event link leaves out %d" % (
        (R2["exact"]["cap"] != S2["truth"]["cap"])[cand].sum(), (R2["truncate"]["cap"] != S2["truth"]["cap"])[cand].sum(),
        min((S2["chain"][g_]["cap"] != S2["truth"]["cap"])[cand].sum() for g_ in grid), max((S2["chain"][g_]["cap"] != S2["truth"]["cap"])[cand].sum() for g_ in grid), len(grid),
        (R2["post"]["cap"] != S2["truth"]["cap"])[cand].sum(), A["unresolved"]))
    lands = [g_ for g_ in grid if right(CHAIN[g_]) and earned(S2["chain"][g_]["top"][Pb], R2["golden"]["top"][Pb]) and earned(S2["chain"][g_]["top"][Qb], R2["golden"]["top"][Qb])]
    print("NOT HELD  the link does not survive a match on value and time: with steps 1 and 3 done the golden's way, a level-continuity match across each dated change lands the list and both of step 2's figures at %d of its %d settings (it fails at %s); step 2 is hard against the exact-key join and against cutting the history at the last dated change, and the continuity match is a valid second route" % (
        len(lands), len(grid), [g_ for g_ in grid if g_ not in lands] or "none"))
    need(not earned(R2["truncate"]["top"][Pb], R2["golden"]["top"][Pb]) and not earned(R2["truncate"]["top"][Qb], R2["golden"]["top"][Qb]) and not right(OFS["S2"]), "cutting the history at the last dated change lands step 2")
    need(not earned(R2["exact"]["top"][Pb], R2["golden"]["top"][Pb]) and not earned(R2["exact"]["top"][Qb], R2["golden"]["top"][Qb]), "the exact-key join lands one of step 2's figures")
    print("STEP 3 supply lost, MWh (per thermal trip, per reconditioning shutdown, share of trips sustained):")
    for lab, key in (("filed definition, feeder by feeder", "golden"), ("the outage system's own figure", "headline"), ("ticket load until the last feeder", "last_back"), ("read off site type", "site_type"),
                     ("tickets over 1 minute", "cut1"), ("tickets over 5 minutes", "cut5"), ("tickets over 15 minutes", "cut15")):
        print("  %-36s %8.3f  %8.3f  %.3f" % (lab, R3[key]["e_trip"], R3[key]["e_shut"], R3[key]["sustained"]))
    print("  the process's own minutes: %.3f and %.3f; the %d rebuilds of the count: %.3f to %.3f and %.3f to %.3f" % (S3["truth"]["e_trip"], S3["truth"]["e_shut"], len(S3["family"]),
          min(f["e_trip"] for f in S3["family"]), max(f["e_trip"] for f in S3["family"]), min(f["e_shut"] for f in S3["family"]), max(f["e_shut"] for f in S3["family"])))
    for key in ("cut1", "cut5", "cut15", "last_back", "headline"):
        need(not earned(R3[key]["e_trip"], R3["golden"]["e_trip"]) and not earned(R3[key]["e_shut"], R3["golden"]["e_shut"]), "a short count lands one of step 3's figures (%s)" % key)
    rc = A["recur"]
    print("CHECK  trips per bay in a summer, for bays restored before it that tripped the summer before (%d bay-summers): observed %.3f; implied by the golden %.3f, by the pooled model %.3f, by the pooled model with attributes %.3f" % (
        rc["n"], rc["observed"], rc["gold"], rc["pool"], rc["rig"]))

    # ---- the spec
    S1L = lambda key: "S1" in key.split("+"); S2L = lambda key: "S2" in key.split("+"); S3L = lambda key: "S3" in key.split("+")
    keys = list(LAT)
    members = {}
    for m_ in mem(G):
        members[m_] = {"lines": [0.0], "truth": mem(T)[m_], "golden": mem(G)[m_], "family": [mem(r)[m_] for r in FAM],
                       "routes": {"direct": mem(refl)[m_], "rigorous": mem(RIG)[m_]}}
    def fig(fid, step, g_, fam, lost, own, rig, gen, cut):
        return {"id": fid, "step": step, "golden": float(g_), "family": [float(v) for v in fam], "lattice": {key: float(lost if own(key) else g_) for key in keys},
                "routes": {"rigorous": float(rig), "generous": float(gen), "hedge": float(lost), "cutoff": float(cut)}}
    v2 = S2["variants"]
    figures = [
        fig("F1_share_of_waiting_trips_owed_to_the_wait", "1", R1["golden"]["share"], f1, R1["pooled"]["share"], S1L, R1["rigorous"]["share"], R1["generous"]["share"], R1["cutoff"]["share"]),
        fig("F2_trips_the_clause_prevents", "1", R1["golden"]["prevented"], f2, R1["pooled"]["prevented"], S1L, R1["rigorous"]["prevented"], R1["generous"]["prevented"], R1["cutoff"]["prevented"]),
        fig("F3_peak_over_rating_bay_%d" % Pb, "2", R2["golden"]["top"][Pb], [v["top"][Pb] for v in v2], R2["exact"]["top"][Pb], S2L, R2["truncate"]["top"][Pb], R2["chain"]["top"][Pb], R2["truncate"]["top"][Pb]),
        fig("F4_peak_over_rating_bay_%d" % Qb, "2", R2["golden"]["top"][Qb], [v["top"][Qb] for v in v2], R2["exact"]["top"][Qb], S2L, R2["truncate"]["top"][Qb], R2["chain"]["top"][Qb], R2["truncate"]["top"][Qb]),
        fig("F5_supply_lost_per_trip", "3", R3["golden"]["e_trip"], [f["e_trip"] for f in S3["family"]], R3["headline"]["e_trip"], S3L, R3["last_back"]["e_trip"], R3["last_back"]["e_trip"], R3["cut5"]["e_trip"]),
        fig("F6_supply_lost_per_shutdown", "3", R3["golden"]["e_shut"], [f["e_shut"] for f in S3["family"]], R3["headline"]["e_shut"], S3L, R3["last_back"]["e_shut"], R3["last_back"]["e_shut"], R3["cut5"]["e_shut"]),
    ]
    run_routes = {"generous": mem(GEN[mid]), "hedge": mem(refl), "cutoff": mem(CUT[5]),
                  "calibrated": {"none": "no file observes a trip that would not have happened, a unit's own load history or a feeder's interrupted minutes, so there is no slice to calibrate the chain on"}}
    for g_ in [g_ for g_ in grid if g_ != mid]: run_routes["generous:match tolerance %s, window %d days, %s" % (g_[0], g_[1], "fleet-adjusted" if g_[2] else "unadjusted")] = mem(GEN[g_])
    run_routes["cutoff:tickets over 1 minute"] = mem(CUT[1]); run_routes["cutoff:tickets over 15 minutes"] = mem(CUT[15])
    run_routes["generous:pooled model with unit attributes and the continuity match"] = mem(RIGC[mid])
    stumps = {
        "S1": {"axis": "against", "opens": "clause",
               "said_out_loud": "Bays differ permanently in how easily they trip, and the bays that trip most supply most of the weeks spent waiting for the rig, so a trip rate pooled over bays hands their own fragility to the wait.",
               "steps_left": 4, "precedents": ["L09", "L33", "N35"], "sides": {"over": mem(OVER["S1"])},
               "one_fact_shortcut": {"members": mem(OFS["S1"]), "figures": {figures[0]["id"]: float(R1["within"]["share"]), figures[1]["id"]: float(R1["within"]["prevented"])}}},
        "S2": {"axis": "who", "opens": "list",
               "said_out_loud": "The load feed is keyed by control-system point, and a point has belonged to different units at different times, so today's name joined to the register gives some units another unit's history.",
               "steps_left": 4, "precedents": ["N07", "L112", "N09"], "sides": {"over": mem(OVER["S2"])},
               "one_fact_shortcut": {"members": mem(OFS["S2"]), "figures": {figures[2]["id"]: float(R2["truncate"]["top"][Pb]), figures[3]["id"]: float(R2["truncate"]["top"][Qb])}}},
        "S3": {"axis": "what", "opens": zn,
               "said_out_loud": "The outage ticket stays open until the unit is back and signed off, while supply comes back feeder by feeder, often within the minute, so the ticket's load times its duration is not the supply lost.",
               "steps_left": 3, "precedents": ["N30", "L97", "L70"], "sides": {"over": mem(OVER["S3"])},
               "one_fact_shortcut": {"members": mem(OFS["S3"]), "figures": {figures[4]["id"]: float(R3["last_back"]["e_trip"]), figures[5]["id"]: float(R3["last_back"]["e_shut"])}}},
    }
    spec = {
        "task": "task22 Waitaki-Canterbury Grid Lines: the post-trip reconditioning clause for 2027/28 and the seven replacement units",
        "rubric": "v6", "call": "lines", "profile": "each", "members": members, "stumps": stumps,
        "lattice": {key: mem(r) for key, r in LAT.items()},
        "falsification": {"check": "trips per bay in a summer among bays restored before it that tripped the summer before: the work orders and trip records give the observed figure, each model its implied one",
                          "observes_target": False, "truth": float(rc["observed"]), "golden": float(rc["gold"]), "rivals": {"pooled logit": float(rc["pool"]), "pooled logit with unit attributes": float(rc["rig"])}},
        "run_routes": run_routes,
        "steps": {"1": {"title": "how much of the repeat tripping the clause can remove (estimate)", "stumps": ["S1"], "share": 27.0},
                  "2": {"title": "which load history belongs to which unit, and so which bays are capacity matters (link)", "stumps": ["S2"], "share": 26.0},
                  "3": {"title": "what a trip and a reconditioning shutdown cost in supply under the filed definition (count)", "stumps": ["S3"], "share": 22.0}},
        "figures": figures,
    }
    print("MEMBERS  clause: margin in MWh (positive stands); list: listed bays of the golden's seven, less %.1f; %s: its expected MWh over the list's cut" % (k - 0.5, zn))
    print("GRADED   step 2 figures are for %s and %s" % (name(Pb), name(Qb)))
    print()
    return spec

if __name__ == "__main__":
    import corelib
    spec = build()
    sys.exit(corelib.run(spec))
