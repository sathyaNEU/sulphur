#!/usr/bin/env python3
"""task33 core: unscheduled changeouts of front suspension struts on a three-pit haul fleet, attributed to their causes.

The world is simulated week by week: struts circulate among truck positions through the pit stores and four
workshops; each unscheduled changeout comes from one of several additive hazards (a base rate, rod wear on hours
since the last full rebuild, workshop workmanship early after a job, payload overload, a standing defect of the strut
itself carried by the serial, and a standing defect on the truck side carried by the position). No record says why a
strut came off or holds either standing state. This file builds that world on arrays, runs the golden estimator and
every rival on what the files will hold, and hands the spec to corelib.

Two stumps, level 4: S1 the serial's state (opens D), S2 the position's state under the refit rule (opens A).
`python3 core.py` prints the definitions, the core table, the battery with its admission tests, the bands, the
halfway routes, the falsification check and corelib's verdict; `python3 core.py --sweep` runs the whole core on seeds 11 to 18.

Arithmetic on the world's own arrays: nothing here reads a prompt.
"""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".claude", "skills", "stumping"))

SEED = 14
NPIT, NTR, NPOSPT = 3, 200, 2
NPOS = NPIT * NTR * NPOSPT
NSPARE = 28                           # spare struts each site's store opens with
NW_OBS, NW = 312, 364                 # six recorded years (2021 to 2026) and the forward year 2027
NYR = NW // 52
TAU = 350.0                           # hours over which an early failure after a job shows
CAL_H = 120.0                         # a calendar week fitted, counted as 120 hours, for the calendar reading of exposure
SHOPS = ("new", "A", "B", "C", "D")   # 0 a new strut from the maker; A the maker's exchange centre; B the regional
                                      # hydraulic shop; C the north pit's own workshop; D the south pit's contractor
PAR = dict(b0=2.0e-5, aw=5.0e-5, gw=3.0, c=(0.010, 0.37, 0.36, 0.035, 0.36), ref=6000.0,
           lamP=1 / 150.0, piP=0.05, epit=(2.3, 1.5, 0.12), q=0.35, qserv=0.25, aP=0.08,
           lamU=1 / 300.0, piU=0.12, clr=(0.0, 0.90, 0.05), aU=0.004, delta=1.0e-4,
           rmax0=8000.0, rmax1=9000.0, wk_policy=156, wk_contract=182, serv_int=9000.0, nojob=0.5)
CAUSES = ("base", "wear", "strut", "duty", "truck", "new", "A", "B", "C", "D")


def shop_for(pit, wk, scope, par):
    """Who does the job. scope 1 full rebuild, 2 reseal."""
    if scope == 1:
        return 1 if (wk < par["wk_contract"] or pit == 0) else 2
    return (3, 2, 4)[pit]


def simulate(seed, par=PAR):
    rng = np.random.default_rng(seed)
    ntruck = NPIT * NTR
    pit_of_truck = np.repeat(np.arange(NPIT), NTR)
    truck_of_pos = np.repeat(np.arange(ntruck), NPOSPT)
    pit_of_pos = pit_of_truck[truck_of_pos]
    pit_year = np.array([[118, 120, 121, 119, 122, 124, 118], [112, 113, 111, 115, 117, 118, 121],
                         [120, 119, 122, 124, 126, 127, 130]], float)       # hours a truck runs in a week, by pit and year
    avail = rng.uniform(0.9, 1.05, ntruck)
    ncirc = 4
    base_share = np.array([[0.04, 0.07, 0.11, 0.16], [0.05, 0.08, 0.12, 0.20], [0.03, 0.06, 0.09, 0.13]])
    yr_fac = np.ones((NPIT, ncirc, NYR))
    yr_fac[0, :, 3:] *= 0.75          # north pit: loading practice tightened from 2024
    yr_fac[1, 2:, 4:] *= 1.6          # middle pit: the larger shovel on two circuits from 2025
    yr_fac[2, :, 5:] *= 1.25          # south pit: deeper benches from 2026
    circ = rng.integers(0, ncirc, ntruck)
    nunit0 = NPOS + NPIT * NSPARE
    cap = nunit0 + 4000
    u_tsr = np.zeros(cap); u_tsw = np.zeros(cap); u_shop = np.zeros(cap, int); u_scope = np.zeros(cap, int); u_G = np.zeros(cap, bool)
    u_tsr[:NPOS] = rng.uniform(0, 8000, NPOS)
    fresh = rng.random(NPOS) < 0.45
    u_tsw[:NPOS] = np.where(fresh, u_tsr[:NPOS], np.minimum(u_tsr[:NPOS], rng.uniform(0, 5000, NPOS)))
    u_shop[:NPOS] = np.where(fresh, 1, np.array([3, 2, 4])[pit_of_pos])
    u_scope[:NPOS] = np.where(fresh, 1, 2)
    u_shop[NPOS:nunit0] = 1; u_scope[NPOS:nunit0] = 1
    nunit = nunit0
    stores = [[(0, NPOS + k * NSPARE + j) for j in range(NSPARE)] for k in range(NPIT)]
    pos_unit = np.arange(NPOS)
    pos_F = rng.random(NPOS) < 0.03 * np.array(par["epit"])[pit_of_pos]
    u_G[:NPOS] = rng.random(NPOS) < 0.06 * u_tsr[:NPOS] / 4000.0
    pos_tsi = np.minimum(u_tsw[:NPOS], rng.uniform(0, 6000, NPOS))
    pos_spell = np.arange(NPOS)
    pos_aj0 = None
    truck_hours = rng.uniform(0, par["serv_int"], ntruck)
    serv_left = np.zeros(ntruck, int)
    S = dict(pos=list(range(NPOS)), unit=list(range(NPOS)), w0=[0] * NPOS, w1=[-1] * NPOS, end=[0] * NPOS,
             cause=[-1] * NPOS, shop=list(u_shop[:NPOS]), scope=list(u_scope[:NPOS]), afterjob=[0] * NPOS,
             tsr0=list(u_tsr[:NPOS]), infault0=list(pos_F.astype(int)), urogue0=list(u_G[:NPOS].astype(int)), fixrec=[0] * NPOS)
    R = {k: np.zeros((NW, NPOS)) for k in ("e", "tsr", "tsw", "tsi", "x", "cal")}
    R["spell"] = np.zeros((NW, NPOS), int); R["ev"] = np.zeros((NW, NPOS), bool); R["F"] = np.zeros((NW, NPOS), bool)
    jobs = []                                     # (week, unit, shop, scope, pit, hours since rebuild on arrival)
    T = np.zeros((NYR, NPIT, len(CAUSES)))        # expected changeouts by year, pit and true cause
    refacc = np.zeros(2)                          # wear changeouts expected and hours run, on rods under the reference age
    wear_hi = np.zeros((NYR, NPIT)); e_hi = np.zeros((NYR, NPIT)); hours = np.zeros((NYR, NPIT))
    kpi_def = np.zeros(5)                         # 2026 changeouts inside the warranty window, by workshop, caused by a standing defect
    shop_exp = np.zeros((NYR, 5))                 # workmanship changeouts expected on fitments made after a job, by year and workshop
    pos_aj = np.zeros(NPOS, bool)
    cvec = np.array(par["c"]); epit = np.array(par["epit"])

    cores = []

    def fit_from_store(pit, wk, exchange):
        """The refit rule: after a strut comes off inside the warranty window the position is refitted from exchange
        stock (a unit fresh from a full rebuild, else a new one from the maker), never with a resealed or used unit;
        every other changeout draws resealed and used serviceable units first, then whatever the stores hold. A new
        strut comes from the maker against a core: the longest-held resealed or used strut in the stores goes back to
        the maker and leaves the fleet."""
        nonlocal nunit
        for pas in ((1,) if exchange else (0, 2)):
            for k2 in [pit] + [k for k in range(NPIT) if k != pit]:    # the pit's own store, then a neighbour's
                st = stores[k2]
                for i, (rw, u) in enumerate(st):
                    fresh = u_tsw[u] == 0 and u_scope[u] != 2           # fresh from a full rebuild, or never fitted
                    if rw <= wk and (pas == 2 or fresh == (pas == 1)):
                        st.pop(i)
                        return u
        for k2 in [pit] + [k for k in range(NPIT) if k != pit]:        # the core handed back for the new strut
            st = stores[k2]
            hit = [i for i, (rw, v) in enumerate(st) if rw <= wk and not (u_tsw[v] == 0 and u_scope[v] != 2)]
            if hit:
                cores.append((wk, st.pop(hit[0])[1]))
                break
        u = nunit; nunit += 1                                            # a new strut from the maker
        u_tsr[u] = 0; u_tsw[u] = 0; u_shop[u] = 0; u_scope[u] = 0; u_G[u] = False
        return u

    def send(u, pit, wk, planned):
        rmax = par["rmax0"] if wk < par["wk_policy"] else par["rmax1"]
        if planned and u_tsr[u] < rmax - 1500:
            stores[pit].append((wk + 1, u))                              # checked and re-gassed on site, returned to the store: no job
            return
        scope = 2 if (u_tsr[u] < rmax and not planned) else 1            # a reseal only ever follows a breakdown
        sh = shop_for(pit, wk, scope, par)
        jobs.append((wk, u, sh, scope, pit, u_tsr[u]))
        if u_G[u] and rng.random() < par["clr"][scope]:
            u_G[u] = False                                               # the job put the strut's own defect right
        if scope == 1:
            u_tsr[u] = 0
        u_tsw[u] = 0; u_shop[u] = sh; u_scope[u] = scope
        stores[pit].append((wk + int(rng.integers(3, 7)), u))

    def new_spell(p, u, wk):
        sid = len(S["pos"])
        S["pos"].append(p); S["unit"].append(u); S["w0"].append(wk); S["w1"].append(-1); S["end"].append(0)
        S["cause"].append(-1); S["shop"].append(int(u_shop[u])); S["scope"].append(int(u_scope[u]))
        S["afterjob"].append(int(u_tsw[u] == 0)); S["tsr0"].append(float(u_tsr[u]))
        S["infault0"].append(int(pos_F[p])); S["urogue0"].append(int(u_G[u])); S["fixrec"].append(0)
        pos_unit[p] = u; pos_tsi[p] = 0.0; pos_spell[p] = sid; pos_aj[p] = u_tsw[u] == 0

    for wk in range(NW):
        yr = wk // 52
        if wk % 52 == 0 and wk > 0:
            mv = rng.random(ntruck) < 0.2
            circ[mv] = rng.integers(0, ncirc, mv.sum())
        hrs_t = pit_year[pit_of_truck, yr] * avail * rng.normal(1.0, 0.08, ntruck).clip(0.6, 1.3)
        hrs_t[serv_left > 0] = 0.0
        serv_left = np.maximum(serv_left - 1, 0)
        x_t = 2.2 * base_share[pit_of_truck, circ] * yr_fac[pit_of_truck, circ, yr] * rng.lognormal(0, 0.25, ntruck)
        e = hrs_t[truck_of_pos]; x = x_t[truck_of_pos]
        u = pos_unit
        tsr = u_tsr[u]; tsw = u_tsw[u]; sh = u_shop[u]
        dec = np.exp(-tsw / TAU) - np.exp(-(tsw + e) / TAU)
        comp = np.zeros((6, NPOS))
        comp[0] = par["b0"] * e
        comp[1] = par["aw"] * (((tsr + e / 2) / 10000.0) ** par["gw"]) * e
        comp[2] = np.where(u_G[u], par["lamU"] * e, 0.0)
        comp[3] = par["delta"] * x * e
        comp[4] = np.where(pos_F, par["lamP"] * e, 0.0)
        comp[5] = cvec[sh] * dec
        H = comp.sum(0)
        uu_ = rng.random(NPOS)
        pe = 1 - np.exp(-H)
        ev = uu_ < pe
        frac = np.where(ev, -np.log1p(-uu_) / np.maximum(H, 1e-12), 1.0)       # share of the week run before the changeout
        e_run = e * frac
        R["spell"][wk] = pos_spell; R["e"][wk] = e_run; R["tsr"][wk] = tsr; R["tsw"][wk] = tsw; R["tsi"][wk] = pos_tsi
        R["x"][wk] = x; R["ev"][wk] = ev; R["F"][wk] = pos_F; R["cal"][wk] = np.where(e > 0, CAL_H * frac, 0.0)
        w = pe / np.maximum(H, 1e-12)
        for k in (0, 1, 3):
            np.add.at(T[yr, :, k], pit_of_pos, comp[k] * w)
        np.add.at(T[yr, :, 2], pit_of_pos, comp[2] * w); np.add.at(T[yr, :, 4], pit_of_pos, comp[4] * w)
        np.add.at(T[yr], (pit_of_pos, 5 + sh), comp[5] * w)
        np.add.at(shop_exp[yr], sh[pos_aj], (comp[5] * w)[pos_aj])
        lo = tsr < par["ref"]
        refacc += [(comp[1] * w)[lo].sum(), e[lo].sum()]
        np.add.at(wear_hi[yr], pit_of_pos[~lo], (comp[1] * w)[~lo]); np.add.at(e_hi[yr], pit_of_pos[~lo], e[~lo])
        np.add.at(hours[yr], pit_of_pos, e_run)
        if yr == 5:
            inw = (pos_tsi < 2000.0) & pos_aj
            np.add.at(kpi_def, sh[inw], ((comp[2] + comp[4]) * w)[inw])
        u_tsr[u] += e_run; u_tsw[u] += e_run; pos_tsi += e_run
        truck_hours += hrs_t
        for p in np.flatnonzero(ev):
            k = int(rng.choice(6, p=comp[:, p] / H[p]))
            sid = pos_spell[p]
            S["w1"][sid] = wk; S["end"][sid] = 1; S["cause"][sid] = k if k < 5 else 5 + int(sh[p])
            pit = pit_of_pos[p]
            if pos_F[p]:
                if rng.random() < par["q"]:
                    pos_F[p] = False                              # the mounting is put right while the strut is off
                    S["fixrec"][sid] = int(rng.random() < 0.25)   # one repair in four is written up as a mounting repair
            elif rng.random() < par["piP"] * epit[pit]:
                pos_F[p] = True                                   # the collapse damaged the mounting
            if not u_G[pos_unit[p]] and rng.random() < par["piU"]:
                u_G[pos_unit[p]] = True                           # the collapse scored the rod and barrel
            send(pos_unit[p], pit, wk, planned=False)
            new_spell(p, fit_from_store(pit, wk + 1, pos_tsi[p] < KPI_H), wk + 1)
        due = (truck_hours >= par["serv_int"]) & (serv_left == 0)
        for t in np.flatnonzero(due):                             # the major service: both struts changed as planned work
            truck_hours[t] = 0.0
            serv_left[t] = 2
            pit = pit_of_truck[t]
            for p in np.flatnonzero(truck_of_pos == t):
                if ev[p]:
                    continue
                sid = pos_spell[p]
                S["w1"][sid] = wk; S["end"][sid] = 2
                if pos_F[p]:
                    if rng.random() < par["qserv"]:
                        pos_F[p] = False
                elif rng.random() < par["aP"] * epit[pit]:
                    pos_F[p] = True                               # the mounting disturbed at reassembly
                if not u_G[pos_unit[p]] and rng.random() < par["aU"]:
                    u_G[pos_unit[p]] = True                       # handling damage on the way to the store
                send(pos_unit[p], pit, wk, planned=True)
                new_spell(p, fit_from_store(pit, wk + 1, False), wk + 1)
    S = {k: np.array(v) for k, v in S.items()}
    S["w1"] = np.where(S["w1"] < 0, NW - 1, S["w1"])
    S["pit"] = pit_of_pos[S["pos"]]
    href = refacc[0] / refacc[1]
    truth = dict(T=T, wear_excess=wear_hi - href * e_hi, hours=hours, kpi_def=kpi_def, shop_exp=shop_exp)
    return dict(S=S, R=R, jobs=np.array(jobs, float), truth=truth, pit_of_pos=pit_of_pos, cores=cores, nunit0=nunit0, nunit=nunit)


def observe(Wd):
    """What the record holds at the end of 2026: the first six years, spells still running closed as censored."""
    S = Wd["S"]; keep = S["w0"] < NW_OBS
    So = {k: v[keep].copy() for k, v in S.items()}
    late = So["w1"] >= NW_OBS
    So["end"][late] = 0; So["w1"][late] = NW_OBS - 1; So["cause"][late] = -1
    Ro = {k: v[:NW_OBS] for k, v in Wd["R"].items()}
    return So, Ro





# ---------------------------------------------------------------------------------------------------------------
# What an analyst can build from the files: one row per fitment, rod-hours band, job-hours band, warranty-window
# flag and year, with the operating hours run and the changeout (if one fell in the row).
R_EDGES = (0.0, 6000.0, 8000.0, 10000.0, 12000.0, 1e9)     # hours since the last full rebuild; the first band is the reference
W_EDGES = (0.0, 150.0, 400.0, 800.0, 1500.0, 1e9)          # hours since the last workshop job; the last band is the reference
KPI_H = 2000.0                                             # the agreement's warranty window, in fitted hours
HALF_WK = 156                                              # the record's two halves: 2021 to 2023, 2024 to 2026
# (the partial pooling's pull is estimated in the fit, by the method of moments; no constant is set here)                                         # pseudo-hours at the pooled profile in the shrunk workmanship rebuild


def build_rows(S, R, r_edges=R_EDGES, w_edges=W_EDGES, weeks=None, remap=None, expo="e"):
    nw = R["e"].shape[0]
    wk = np.repeat(np.arange(nw), R["e"].shape[1])
    m = R["e"].ravel() > 0
    if weeks is not None:
        m &= weeks[wk]
    sp = R["spell"].ravel()
    if remap is not None:
        sp = remap[sp]; m &= sp >= 0
    sp = sp[m]; e = R[expo].ravel()[m]; ev = R["ev"].ravel()[m]; x = R["x"].ravel()[m]
    rb = np.searchsorted(r_edges, R["tsr"].ravel()[m], side="right") - 1      # the clocks as they stood when the week began
    wb = np.searchsorted(w_edges, R["tsw"].ravel()[m], side="right") - 1
    fb = (R["tsi"].ravel()[m] < KPI_H).astype(int)                            # inside the warranty window of fitted hours
    yr = wk[m] // 52
    key = (((sp.astype(np.int64) * len(r_edges) + rb) * len(w_edges) + wb) * 2 + fb) * NYR + yr
    uq, inv = np.unique(key, return_inverse=True)
    n = len(uq)
    out = {}
    for nm, v in (("spell", sp), ("rb", rb), ("wb", wb), ("fb", fb), ("yr", yr)):
        a = np.zeros(n, int); a[inv] = v; out[nm] = a
    out["e"] = np.bincount(inv, e, n); out["ex"] = np.bincount(inv, e * x, n); out["ev"] = np.bincount(inv, ev, n)
    out["nrb"] = len(r_edges) - 1; out["nwb"] = len(w_edges) - 1
    return out


def sub_rows(rows, mask):
    return {k: (v[mask] if isinstance(v, np.ndarray) else v) for k, v in rows.items()}


def sub_spells(S, keep, censor_at=None):
    """The fitments kept, renumbered; with censor_at, a fitment still on at that week is closed there as running."""
    S2 = {k: v[keep].copy() for k, v in S.items()}
    if censor_at is not None:
        late = S2["w1"] >= censor_at
        S2["end"][late] = 0; S2["w1"][late] = censor_at - 1
    remap = np.full(len(keep), -1); remap[np.flatnonzero(keep)] = np.arange(int(keep.sum()))
    return S2, remap


def order_in(group, w0):
    """Rank of each fitment in its group's own sequence (a position's fitments, a strut's fitments) and the one before."""
    n = len(group)
    o = np.lexsort((w0, group))
    g = group[o]
    start = np.r_[True, g[1:] != g[:-1]]
    idx = np.arange(n)
    first = np.maximum.accumulate(np.where(start, idx, 0))
    rank = np.zeros(n, int); rank[o] = idx - first
    pred = np.full(n, -1); pred[o[1:][~start[1:]]] = o[:-1][~start[1:]]
    _, gid = np.unique(group, return_inverse=True)
    return gid, rank, pred, int(rank.max()) + 1, int(gid.max()) + 1


def chain(gid, rank, nmax, ng, lr, stay, on, pi0):
    """Forward-backward over a two-state chain per group. lr: the fitment's likelihood with the state on over off;
    stay, on: the chance the state is on at the fitment's start given it was on, or off, at the start of the one
    before. Returns the smoothed chance, the pair chances, the log-likelihood and the chance from the past alone."""
    LR = np.ones((ng, nmax)); LR[gid, rank] = lr
    ST = np.zeros((ng, nmax)); ST[gid, rank] = stay
    ON = np.zeros((ng, nmax)); ON[gid, rank] = on
    f1 = np.zeros((ng, nmax)); c = np.ones((ng, nmax)); PR = np.zeros((ng, nmax))
    prev1 = np.zeros(ng)
    for j in range(nmax):
        to1 = np.full(ng, pi0) * (ST[:, 0] < 0) if j == 0 else prev1 * ST[:, j] + (1 - prev1) * ON[:, j]
        PR[:, j] = to1
        num1 = to1 * LR[:, j]; den = num1 + (1 - to1)
        f1[:, j] = num1 / den; c[:, j] = den; prev1 = f1[:, j]
    b0 = np.ones(ng); b1 = np.ones(ng)
    G1 = np.zeros((ng, nmax)); X11 = np.zeros((ng, nmax)); X01 = np.zeros((ng, nmax)); X00 = np.zeros((ng, nmax))
    for j in range(nmax - 1, -1, -1):
        fj = f1[:, j]
        G1[:, j] = fj * b1 / (fj * b1 + (1 - fj) * b0)
        if j > 0:
            fp = f1[:, j - 1]
            t11 = ST[:, j]; t01 = ON[:, j]
            e1 = LR[:, j] * b1; e0 = b0
            n11 = fp * t11 * e1; n10 = fp * (1 - t11) * e0; n01 = (1 - fp) * t01 * e1; n00 = (1 - fp) * (1 - t01) * e0
            tot = n11 + n10 + n01 + n00
            X11[:, j] = n11 / tot; X01[:, j] = n01 / tot; X00[:, j] = n00 / tot
            nb1 = t11 * e1 + (1 - t11) * e0; nb0 = t01 * e1 + (1 - t01) * e0
            sc = nb1 + nb0
            b1 = nb1 / sc; b0 = nb0 / sc
    return G1[gid, rank], X11[gid, rank], X01[gid, rank], X00[gid, rank], float(np.log(c).sum()), PR[gid, rank]


def fit(rows, S, pos=True, unit=True, duty="pool", base="pit", ind=("shop",), ws="free", wear="pool", lam_p="pool",
        lam_u="pool", clear_p="pool", onset="pit", kap_by="scope", state_shape="flat", link="add", mem_p=True,
        mem_u=True, iters=400, tol=1e-3, init=None, fixed=None, mw=None, fw=None):
    """Additive competing hazards on the rows, with two standing-defect states carried from fitment to fitment: one
    on the position (the truck side), one on the strut (the serial). A state can come on, or be put right, only
    between fitments. Fitted by EM; the two chains pass each other their beliefs about a shared fitment (each sees
    the fitment's likelihood averaged over the other's state).
      base "one" | "pit" | "pityear"; duty False | "pool" | "pit"; wear "pool" | "pit"
      ind: the cells a workmanship profile is fitted in, a tuple of "shop", "scope", "pit", "half", or "pool"
      ws "free" | "shape" (a level per cell times one profile over the job bands) | "shrink" (each cell's rate
         pulled to the pooled profile, the pull on each job band set by the method of moments from the spread of
         the cells' rates about the pooled rate)
      lam_p, lam_u "pool" | "pit"; clear_p "pool" | "pit"; onset "pit" | "pool"
      kap_by "scope" (the strut's chances by the job since: none, full rebuild, reseal) | "one" | "shopscope"
      state_shape "flat" | "two" (a state's hazard free inside and past the warranty window)
      link "add" | "mult" (a state multiplies the fitment's other hazards instead of adding to them)
      mem_p, mem_u False: the state has no memory (each fitment is on a defect with one fleet-wide chance)
      mw, fw: 0/1 weights on the rows and on the fitments; the chances and rates are then estimated from the
         weighted rows and fitments alone, while the states are still tracked over the whole record"""
    sp = rows["spell"]; e = rows["e"]; ev = rows["ev"]; ex = rows["ex"]
    n = len(e); nsp = len(S["pos"]); fixed = fixed or {}
    pit = S["pit"][sp]; shop = S["shop"][sp]; scope = S["scope"][sp]
    bi = np.zeros(n, int) if base == "one" else (pit.copy() if base == "pit" else pit * NYR + rows["yr"])
    nb = int(bi.max()) + 1
    nrb = rows["nrb"] - 1
    wi = np.where(rows["rb"] > 0, rows["rb"] - 1, -1)
    if wear == "pit":
        wi = np.where(wi >= 0, wi + pit * nrb, -1); nw = nrb * NPIT
    else:
        nw = nrb
    nwb = rows["nwb"] - 1
    early = rows["wb"] < nwb
    if ind == "pool":
        g = np.minimum(shop, 1); ngp = 2
    else:
        fac = {"shop": (shop, 5), "scope": (scope, 3), "pit": (pit, NPIT), "half": ((rows["yr"] >= HALF_WK // 52).astype(int), 2)}
        g = np.zeros(n, int); ngp = 1
        for nm in ind:
            g = g * fac[nm][1] + fac[nm][0]; ngp *= fac[nm][1]
    si = np.where(early, g * nwb + rows["wb"], -1); ns = ngp * nwb
    di = pit if duty == "pit" else np.zeros(n, int); nd = NPIT if duty == "pit" else 1
    wm = wi >= 0; sm = si >= 0
    mwv = np.ones(n) if mw is None else np.asarray(mw, float)
    em = e * mwv
    eb = np.maximum(np.bincount(bi, em, nb), 1e-9)
    ew = np.maximum(np.bincount(wi[wm], em[wm], nw), 1e-9)
    es = np.bincount(si[sm], em[sm], ns)
    xr = ex / e; exs = np.maximum(np.bincount(di, ex * mwv, nd), 1e-9)
    E = np.bincount(sp, e, nsp); evrow = ev > 0; evs = np.bincount(sp, ev, nsp) > 0
    Em = np.bincount(sp, em, nsp)
    fwv = np.ones(nsp) if fw is None else np.asarray(fw, float)
    assert mw is None or (link == "add" and state_shape == "flat")
    Efb = np.bincount(sp, e * rows["fb"], nsp)                      # hours run inside the warranty window
    evfb = np.zeros(nsp, bool); evfb[sp[evrow]] = rows["fb"][evrow] == 1
    spit = S["pit"]
    # the two sequences
    pg, prank, ppred, pnmax, png = order_in(S["pos"], S["w0"])
    ug, urank, upred, unmax, ung = order_in(S["unit"], S["w0"])
    pt = np.where(ppred >= 0, S["end"][np.maximum(ppred, 0)], 0)    # how the fitment before at this position ended
    ut = np.where(upred >= 0, S["end"][np.maximum(upred, 0)], 0)    # how this strut's fitment before ended
    btw = np.where(S["afterjob"] == 1, S["scope"], 0)               # the job since: 0 none, 1 full rebuild, 2 reseal
    ki = btw if kap_by == "scope" else (np.minimum(btw, 1) if kap_by == "one" else np.where(btw > 0, S["shop"] * 2 + btw - 1, 0))
    nk = 10 if kap_by == "shopscope" else (3 if kap_by == "scope" else 2)
    lgp = np.zeros(nsp, int) if lam_p == "pool" else spit.copy()
    lgu = np.zeros(nsp, int) if lam_u == "pool" else spit.copy()
    cgp = np.zeros(nsp, int) if clear_p == "pool" else spit.copy()
    ci = spit if onset == "pit" else np.zeros(nsp, int)
    nci = int(ci.max()) + 1
    pgc = np.zeros(png, int); pgc[pg] = ci                         # the onset cell of each position's sequence
    k0 = np.full(nk, 0.6); k0[0] = 1.0
    ugk = np.zeros(ung, int); ugk[ug[upred < 0]] = ki[upred < 0]      # the job-since cell of each strut's first fitment
    P = dict(th_b=np.full(nb, ev.sum() / e.sum() * 0.3), th_w=np.full(nw, 1e-5), th_s=np.full(ns, 2e-5), delta=np.full(nd, 5e-5),
             lamP=np.full(int(lgp.max()) + 1, 1.5e-3), lamU=np.full(int(lgu.max()) + 1, 1.0e-3), lamP2=1.0, lamU2=1.0,
             p11=np.full(int(cgp.max()) + 1, 0.6), ps=0.5, apl=np.full(int(ci.max()) + 1, 0.01),
             cP=np.full(int(ci.max()) + 1, 0.05), pi0P=np.full(int(ci.max()) + 1, 0.03),
             kap=k0, au=0.01, cU=np.full(nk, 0.05), pi0U=0.05, shU=np.full(nk, 0.05), mulP=0.3, mulU=0.3)
    if link == "mult":
        P["lamP"] = np.full(1, 3.0); P["lamU"] = np.full(1, 3.0)
    if init is not None:
        for k, v in init.items():
            if k in P and np.shape(v) == np.shape(P[k]) and not (link == "mult" and k in ("lamP", "lamU")):
                P[k] = np.array(v, float).copy() if np.ndim(v) else float(v)
    if not duty:
        P["delta"] = np.zeros(nd)
    for k, v in fixed.items():
        P[k] = np.array(v, float).copy() if np.ndim(v) else float(v)
    piU = np.full(nsp, 0.05); piP = np.full(nsp, 0.03)
    ppri = np.zeros(nsp); upri = np.zeros(nsp)
    prev = None; calm = 0
    for it in range(iters):
        hb = P["th_b"][bi]
        hw = np.where(wm, P["th_w"][np.maximum(wi, 0)], 0.0)
        hs = np.where(sm, P["th_s"][np.maximum(si, 0)], 0.0)
        hd = P["delta"][di] * xr
        h0 = hb + hw + hs + hd
        H0 = np.bincount(sp, h0 * e, nsp)
        h0l = np.ones(nsp); h0l[sp[evrow]] = h0[evrow]
        two = P["lamP2"] if state_shape == "two" else 1.0; twou = P["lamU2"] if state_shape == "two" else 1.0
        if link == "mult":
            lp = lp2 = np.zeros(nsp); lu = lu2 = np.zeros(nsp)
            cumP = P["lamP"][0] * H0 if pos else np.zeros(nsp); cumU = P["lamU"][0] * H0 if unit else np.zeros(nsp)
            atP = P["lamP"][0] * h0l if pos else np.zeros(nsp); atU = P["lamU"][0] * h0l if unit else np.zeros(nsp)
        else:
            lp = P["lamP"][lgp] if pos else np.zeros(nsp); lp2 = lp * two
            lu = P["lamU"][lgu] if unit else np.zeros(nsp); lu2 = lu * twou
            cumP = lp * Efb + lp2 * (E - Efb); cumU = lu * Efb + lu2 * (E - Efb)
            atP = np.where(evfb, lp, lp2); atU = np.where(evfb, lu, lu2)   # the state's hazard where the changeout fell
        if link == "both":                                                # the state adds its own hazard and multiplies the others
            cumP = cumP + P["mulP"] * H0 * pos; cumU = cumU + P["mulU"] * H0 * unit
            atP = atP + P["mulP"] * h0l * pos; atU = atU + P["mulU"] * h0l * unit
        aP = np.exp(-cumP) * np.where(evs, 1 + atP / h0l, 1.0)
        aU = np.exp(-cumU) * np.where(evs, 1 + atU / h0l, 1.0)
        aPU = np.exp(-cumP - cumU) * np.where(evs, 1 + (atP + atU) / h0l, 1.0)
        ll = float(-H0.sum() + np.log(h0l[evs]).sum())
        newp = {}; newu = {}
        if pos:
            if mem_p:
                stay = np.where(pt == 1, P["p11"][cgp], np.where(pt == 2, P["ps"], -1.0))
                on = np.where(pt == 1, P["cP"][ci], np.where(pt == 2, P["apl"][ci], 0.0))
            else:
                stay = np.where(ppred >= 0, P["pi0P"][ci], -1.0); on = P["pi0P"][ci]
            LRp = (piU * aPU + (1 - piU) * aP) / (piU * aU + (1 - piU)) if unit else aP
            gP, x11, x01, x00, lz, ppri = chain(pg, prank, pnmax, png, LRp, stay, on, P["pi0P"][pgc])
            ll += lz
            od = gP / np.maximum(1 - gP, 1e-300) / LRp
            piP = od / (1 + od)
            if mem_p:
                un = pt == 1; pl = pt == 2
                gprev = np.where(ppred >= 0, gP[np.maximum(ppred, 0)], 0.0)
                x11 = x11 * fwv; x01 = x01 * fwv; x00 = x00 * fwv; gpw = gprev * fwv; npw = (1 - gprev) * fwv
                newp = {"p11": np.bincount(cgp[un], x11[un], len(P["p11"])) / np.maximum(np.bincount(cgp[un], gpw[un], len(P["p11"])), 1e-9),
                        "ps": x11[pl].sum() / max(gpw[pl].sum(), 1e-9), "apl": np.bincount(ci[pl], x01[pl], nci) / np.maximum(np.bincount(ci[pl], npw[pl], nci), 1e-9),
                        "pi0P": np.bincount(ci[ppred < 0], gP[ppred < 0], nci) / np.maximum(np.bincount(ci[ppred < 0], minlength=nci), 1),
                        "cP": np.bincount(ci[un], x01[un], len(P["cP"])) / np.maximum(np.bincount(ci[un], (x00 + x01)[un], len(P["cP"])), 1e-9)}
            else:
                newp = {"pi0P": np.bincount(ci, gP, nci) / np.maximum(np.bincount(ci, minlength=nci), 1)}
        else:
            piP = np.zeros(nsp)
        if unit:
            if mem_u:
                stay = np.where(upred >= 0, P["kap"][ki], -1.0)
                on = np.where(ut == 1, P["cU"][ki], np.where(ut == 2, P["au"], 0.0))
            else:
                stay = np.where(upred >= 0, P["shU"][ki], -1.0); on = P["shU"][ki]
            LRu = (piP * aPU + (1 - piP) * aU) / (piP * aP + (1 - piP)) if pos else aU
            gU, y11, y01, y00, lz, upri = chain(ug, urank, unmax, ung, LRu, stay, on, P["pi0U"] if mem_u else P["shU"][ugk])
            ll += lz
            od = gU / np.maximum(1 - gU, 1e-300) / LRu
            piU = od / (1 + od)
            if mem_u:
                gprevU = np.where(upred >= 0, gU[np.maximum(upred, 0)], 0.0)
                unU = ut == 1; plU = ut == 2; has = upred >= 0
                y11 = y11 * fwv; y01 = y01 * fwv; y00 = y00 * fwv; guw = gprevU * fwv; nuw = (1 - gprevU) * fwv
                kn = np.bincount(ki[has], y11[has], nk) / np.maximum(np.bincount(ki[has], guw[has], nk), 1e-9)
                kn[0] = 1.0
                cn = np.bincount(ki[unU], y01[unU], nk) / np.maximum(np.bincount(ki[unU], (y00 + y01)[unU], nk), 1e-9)
                newu = {"kap": np.clip(kn, 0.0, 1.0), "cU": cn, "au": y01[plU].sum() / max(nuw[plU].sum(), 1e-9),
                        "pi0U": float(gU[upred < 0].mean())}
            else:
                newu = {"shU": np.bincount(ki, gU, nk) / np.maximum(np.bincount(ki, minlength=nk), 1)}
        else:
            piU = np.zeros(nsp)
        # the fitment's own joint belief over the two states, from what each chain says without this fitment
        if pos and unit:
            w11 = piP * piU * aPU; w10 = piP * (1 - piU) * aP; w01 = (1 - piP) * piU * aU; w00 = (1 - piP) * (1 - piU)
            tot = w11 + w10 + w01 + w00
            ll += float((np.log(tot) - np.log(piP * LRp + 1 - piP) - np.log(piU * LRu + 1 - piU)).sum())
            w11, w10, w01, w00 = w11 / tot, w10 / tot, w01 / tot, w00 / tot
        elif pos:
            w11 = np.zeros(nsp); w10 = gP; w01 = np.zeros(nsp); w00 = 1 - gP
        elif unit:
            w11 = np.zeros(nsp); w10 = np.zeros(nsp); w01 = gU; w00 = 1 - gU
        else:
            w11 = w10 = w01 = np.zeros(nsp); w00 = np.ones(nsp)
        mP = w11 + w10; mU = w11 + w01
        aPr = atP[sp]; aUr = atU[sp]
        i11 = w11[sp] / (h0 + aPr + aUr); i10 = w10[sp] / (h0 + aPr); i01 = w01[sp] / (h0 + aUr); i00 = w00[sp] / h0
        f0 = i11 + i10 + i01 + i00
        r = dict(b=ev * hb * f0, w=ev * hw * f0, s=ev * hs * f0, d=ev * hd * f0, p=ev * aPr * (i11 + i10), u=ev * aUr * (i11 + i01))
        if prev is not None and it > 25 and abs(ll - prev) < tol:
            calm += 1
            if calm >= 3:
                break
        else:
            calm = 0
        prev = ll
        rm = r if mw is None else {k: v * mwv for k, v in r.items()}
        P["th_b"] = np.bincount(bi, rm["b"], nb) / eb
        P["th_w"] = np.bincount(wi[wm], rm["w"][wm], nw) / ew
        Rs = np.bincount(si[sm], rm["s"][sm], ns)
        if ws == "free":
            P["th_s"] = Rs / np.maximum(es, 1e-9)
        elif ws == "shrink":
            R2 = Rs.reshape(ngp, nwb); e2 = es.reshape(ngp, nwb)
            pool = R2.sum(0) / np.maximum(e2.sum(0), 1e-9)
            has = e2 > 0; kk = has.sum(0); et = e2.sum(0)
            rk = np.where(has, R2 / np.maximum(e2, 1e-9), 0.0)
            between = np.maximum((e2 * (rk - pool) ** 2 * has).sum(0) - (kk - 1) * pool, 0.0) / np.maximum(et - (e2 ** 2).sum(0) / np.maximum(et, 1e-9), 1e-9)
            pull = np.where(between > 0, pool / np.maximum(between, 1e-300), 1e12)      # pseudo-hours at the pooled rate
            P["pull"] = pull
            P["th_s"] = ((R2 + pull * pool) / (e2 + pull)).ravel()
        else:
            R2 = Rs.reshape(ngp, nwb); e2 = es.reshape(ngp, nwb)
            th = P["th_s"].reshape(ngp, nwb)
            shp = np.maximum(th.sum(0), 1e-12); shp = shp / shp[0]
            for _ in range(4):
                lev = R2.sum(1) / np.maximum((e2 * shp).sum(1), 1e-9)
                shp = R2.sum(0) / np.maximum((e2 * lev[:, None]).sum(0), 1e-9); shp = shp / max(shp[0], 1e-12)
            lev = R2.sum(1) / np.maximum((e2 * shp).sum(1), 1e-9)
            P["th_s"] = (lev[:, None] * shp[None, :]).ravel()
        if duty:
            P["delta"] = np.bincount(di, rm["d"], nd) / exs
        if pos:
            rps = np.bincount(sp, rm["p"], nsp)
            if link == "both":
                fm = P["mulP"] * h0l / np.maximum(atP, 1e-300)
                P["mulP"] = float((rps * fm).sum() / max((mP * H0).sum(), 1e-9)); rps = rps * (1 - fm)
            if link == "mult":
                P["lamP"] = np.full(1, rps.sum() / max((mP * H0).sum(), 1e-9))
            elif state_shape == "two":
                rp1 = np.bincount(sp, r["p"] * rows["fb"], nsp)
                l1 = np.bincount(lgp, rp1, len(P["lamP"])) / np.maximum(np.bincount(lgp, mP * Efb, len(P["lamP"])), 1e-9)
                P["lamP2"] = (rps - rp1).sum() / max((mP * l1[lgp] * (E - Efb)).sum(), 1e-9); P["lamP"] = l1
            else:
                P["lamP"] = np.bincount(lgp, rps, len(P["lamP"])) / np.maximum(np.bincount(lgp, mP * Em, len(P["lamP"])), 1e-9)
            P.update(newp)
        if unit:
            rus = np.bincount(sp, rm["u"], nsp)
            if link == "both":
                fm = P["mulU"] * h0l / np.maximum(atU, 1e-300)
                P["mulU"] = float((rus * fm).sum() / max((mU * H0).sum(), 1e-9)); rus = rus * (1 - fm)
            if link == "mult":
                P["lamU"] = np.full(1, rus.sum() / max((mU * H0).sum(), 1e-9))
            elif state_shape == "two":
                ru1 = np.bincount(sp, r["u"] * rows["fb"], nsp)
                l1 = np.bincount(lgu, ru1, len(P["lamU"])) / np.maximum(np.bincount(lgu, mU * Efb, len(P["lamU"])), 1e-9)
                P["lamU2"] = (rus - ru1).sum() / max((mU * l1[lgu] * (E - Efb)).sum(), 1e-9); P["lamU"] = l1
            else:
                P["lamU"] = np.bincount(lgu, rus, len(P["lamU"])) / np.maximum(np.bincount(lgu, mU * Em, len(P["lamU"])), 1e-9)
            P.update(newu)
        for k, v in fixed.items():
            P[k] = np.array(v, float).copy() if np.ndim(v) else float(v)
    used = np.bincount(si[sm], e[sm], ns).reshape(ngp, nwb) > 0
    nws = int(used.sum()) if ws != "shape" else int(used.any(1).sum()) + nwb - 1
    two = (1 if state_shape == "two" else 0) + (1 if link == "both" else 0)
    npar = nb + nw + nws + (nd if duty else 0)
    if pos:
        npar += (len(P["lamP"]) + two + len(P["p11"]) + 1 + 3 * nci) if mem_p else (len(P["lamP"]) + nci)
    if unit:
        nku = len(np.unique(ki))
        npar += (len(P["lamU"]) + two + 2 * nku - 1 + 2) if mem_u else (len(P["lamU"]) + nku)
    # what each fitment is expected to hold inside the warranty window from the past alone (the two chances as
    # they stood before the fitment, the hazards as fitted): its other hazards plus the mixture's own
    fbm = rows["fb"] == 1
    H0w = np.bincount(sp[fbm], (h0 * e)[fbm], nsp)
    pa = ppri if pos else np.zeros(nsp); qa = upri if unit else np.zeros(nsp)
    mix = (1 - pa) * (1 - qa) + pa * (1 - qa) * np.exp(-lp * Efb) + (1 - pa) * qa * np.exp(-lu * Efb) + pa * qa * np.exp(-(lp + lu) * Efb)
    ahead = H0w - np.log(np.maximum(mix, 1e-300))
    return dict(P=P, r=r, gP=mP, gU=mU, ll=ll, it=it, npar=npar, h0=h0, ppred=ppred, upred=upred, pt=pt, ut=ut, btw=btw,
                pos=pos, unit=unit, E=E, Efb=Efb, evfb=evfb, lp=lp, lu=lu, lp2=lp2, lu2=lu2, link=link, H0=H0, xr=xr, ahead=ahead)


# ---------------------------------------------------------------------------------------------------------------
# The graded figures, from a fit and from the world.
SITES3 = (("N", 0), ("M", 1), ("S", 2))      # north, middle, south
FIGS = ("opN", "opM", "opS", "A", "B", "C", "D", "clmA", "clmB", "clmC", "clmD")
SHOPCODE = (("A", 1), ("B", 2), ("C", 3), ("D", 4))
SHOPS4 = ("A", "B", "C", "D")
LINES = [11.0, 32.0]       # the service agreement's bands on workmanship returns per 100 jobs fitted: standard met
                           # under 11, improvement plan from 11, step-in from 32


def nfit(S, since=0):
    """Jobs fitted in the record, by workshop (a strut returned from a job and put on a truck)."""
    return {nm: int(((S["shop"] == c) & (S["afterjob"] == 1) & (S["w0"] >= since)).sum()) for nm, c in SHOPCODE}


def figures(rows, S, f, nf=None, since=0):
    """Every graded figure from a fit.
    A to D: workmanship returns per 100 jobs fitted, over the record.
    opN, opM, opS: fitted positions at each pit expected to carry a standing defect of either kind at the end of the
        record (OPEN is their sum; STRUT and TRUCK are the two chances summed separately, printed and not graded).
    clmA to clmD: the 2026 changeouts inside the warranty window booked to the workshop that are more likely than
        not caused by a standing defect (defA to defD are the same chances summed, not graded)."""
    nf = nf or nfit(S, since)
    sp = rows["spell"]; sh = S["shop"][sp]; aj = (S["afterjob"][sp] == 1) & (S["w0"][sp] >= since)
    run = S["end"] == 0
    out = {"STRUT": float(f["gU"][run].sum()), "TRUCK": float(f["gP"][run].sum())}
    out["PULL"] = float((run & (f["gU"] > 0.5)).sum()); out["INSP"] = float((run & (f["gP"] > 0.5)).sum())
    either = 1.0 - (1.0 - f["gU"]) * (1.0 - f["gP"])               # the chance a fitted position carries a standing defect of either kind
    out["OPEN"] = float(either[run].sum())
    for nm, k in SITES3:
        out["op" + nm] = float(either[run & (S["pit"] == k)].sum())
    kpi = (rows["yr"] == 5) & (rows["fb"] == 1) & aj
    dd = f["r"]["p"] + f["r"]["u"]
    claim = kpi & (rows["ev"] > 0) & (dd > 0.5 * rows["ev"])        # a 2026 return inside the window more likely than not caused by a standing defect
    for nm, c in SHOPCODE:
        out[nm] = 100.0 * float(f["r"]["s"][aj & (sh == c)].sum()) / max(nf[nm], 1)
        out["def" + nm] = float(dd[kpi & (sh == c)].sum())
        out["clm" + nm] = float((claim & (sh == c)).sum())
    return out


def truth_figures(Wd, S):
    nf = nfit(S); run = S["end"] == 0
    t = {"STRUT": float(S["urogue0"][run].sum()), "TRUCK": float(S["infault0"][run].sum())}
    t["PULL"] = t["STRUT"]                       # the struts that do carry a defect; the pull list can only name some of them
    t["OPEN"] = float((run & ((S["urogue0"] > 0) | (S["infault0"] > 0))).sum())
    for nm, k in SITES3:
        t["op" + nm] = float((run & (S["pit"] == k) & ((S["urogue0"] > 0) | (S["infault0"] > 0))).sum())
    for nm, c in SHOPCODE:
        t[nm] = 100.0 * float(Wd["truth"]["shop_exp"][:6, c].sum()) / max(nf[nm], 1)
        t["def" + nm] = float(Wd["truth"]["kpi_def"][c]); t["clm" + nm] = t["def" + nm]
    return t


def call_of(d):
    return tuple(sum(1 for l in LINES if d[m] >= l) for m in SHOPS4)


# ---------------------------------------------------------------------------------------------------------------
# The rivals. Fitment-level facts every route can read off the tracker and the job records.
FR_FLAG = 2.0              # the rigorous route flags a serial or a position whose fitted frailty is at least double


def spell_facts(S, rows):
    nsp = len(S["pos"])
    E = np.bincount(rows["spell"], rows["e"], nsp)
    _, _, ppred, _, _ = order_in(S["pos"], S["w0"])
    _, _, upred, _, _ = order_in(S["unit"], S["w0"])
    return dict(E=E, ppred=ppred, upred=upred, yr=np.minimum(S["w1"] // 52, NYR - 1))


def rule_route(S, F, nf, X, base_sub=False, ever=False, around=0):
    """Cut-off attribution. A changeout inside the warranty window is the truck's when the fitment before at the
    position came off unscheduled within X fitted hours, else the strut's when the serial's own fitment before did,
    else the workshop's. X under zero: no flag at all (the agreement's measure as booked). ever: the look-back runs
    over every earlier fitment (the position's last 12 months; the serial's fitments since its last full rebuild).
    around k: a fitment is the truck's when its position holds k or more early returns inside 12 months either side
    of its fitting, itself counted, else the strut's when its serial holds k or more between two full rebuilds.
    base_sub: the workshop keeps only what is over the rate at which struts past the window come off."""
    E = F["E"]; early = (S["end"] == 1) & (E < KPI_H)
    ret = early & (S["afterjob"] == 1)
    bad = (S["end"] == 1) & (E < X)
    fp = np.where(F["ppred"] >= 0, bad[np.maximum(F["ppred"], 0)], False)
    fu = np.where(F["upred"] >= 0, bad[np.maximum(F["upred"], 0)], False)
    if ever:
        o = np.argsort(S["w0"], kind="stable")
        lastp = {}; lastu = {}
        fp = fp.copy(); fu = fu.copy()
        for i in o:
            p = S["pos"][i]; u = S["unit"][i]
            if p in lastp and S["w0"][i] - lastp[p] <= 52:
                fp[i] = True
            if S["afterjob"][i] == 1 and S["scope"][i] == 1:
                lastu.pop(u, None)
            if u in lastu:
                fu[i] = True
            if bad[i]:
                lastp[p] = S["w1"][i]; lastu[u] = 1
    if around:
        o = np.lexsort((S["w0"], S["pos"])); ps_ = S["pos"][o]; w = S["w0"][o]; b = bad[o].astype(float)
        cb = np.r_[0.0, np.cumsum(b)]
        key = ps_.astype(np.int64) * 100000 + w
        lo = np.searchsorted(key, key - 52, side="left"); hi = np.searchsorted(key, key + 52, side="right")
        fp = np.zeros(len(o), bool); fp[o] = (cb[hi] - cb[lo]) >= around
        epi = np.zeros(len(S["pos"]), np.int64)
        o = np.lexsort((S["w0"], S["unit"]))
        newepi = np.r_[True, S["unit"][o][1:] != S["unit"][o][:-1]] | ((S["afterjob"][o] == 1) & (S["scope"][o] == 1))
        epi[o] = np.cumsum(newepi)
        fu = np.bincount(epi, bad.astype(float))[epi] >= around
    run = S["end"] == 0
    out = {"STRUT": float((run & fu & ~fp).sum()), "TRUCK": float((run & fp).sum()), "OPEN": float((run & (fu | fp)).sum())}
    for nm, k in SITES3:
        out["op" + nm] = float((run & (S["pit"] == k) & (fu | fp)).sum())
    late_rate = ((S["end"] == 1) & (E >= KPI_H)).sum() / max(np.maximum(E - KPI_H, 0).sum(), 1.0)
    for nm, c in SHOPCODE:
        mine = ret & (S["shop"] == c)
        keep = mine & ~fp & ~fu
        n = keep.sum() - (late_rate * np.minimum(E[(S["shop"] == c) & (S["afterjob"] == 1) & ~fp & ~fu], KPI_H).sum() if base_sub else 0.0)
        out[nm] = 100.0 * float(n) / max(nf[nm], 1)
        out["def" + nm] = float((mine & (fp | fu) & (F["yr"] == 5)).sum()); out["clm" + nm] = out["def" + nm]
    out["PULL"] = out["STRUT"]
    return out


MIN_KEPT = 30                                              # a workshop needs this many jobs in a slice to be read on it
ROD_AT_FIT = (6000.0, 8000.0, 10000.0, 12000.0)            # rod bands at fitting, hours since the last full rebuild


def window_flags(S, F):
    """Early returns (unscheduled, inside the warranty window) and the two look-back flags at the window."""
    early = (S["end"] == 1) & (F["E"] < KPI_H)
    fp = np.where(F["ppred"] >= 0, early[np.maximum(F["ppred"], 0)], False)
    fu = np.where(F["upred"] >= 0, early[np.maximum(F["upred"], 0)], False)
    return early, fp, fu


def lag_routes(S, F, base):
    """Logistic regression of an early return on the job the fitment follows (none, a new strut, A, B, C, D), site,
    rod band at fitting and two lagged outcomes (the serial's last fitment an early return; the position's last
    fitment one), over the fitments that came off early or ran the window out. Two readings of a workshop's figure,
    each net of the fitted rate of a strut fitted with no job at both lags zero: (i) its fitted rate with both lags
    set to zero; (ii) its booked rate less each lag's average marginal effect times the share of its jobs carrying it."""
    early, fp, fu = window_flags(S, F)
    ok = early | (F["E"] >= KPI_H)
    grp = np.where(S["afterjob"] == 1, S["shop"] + 1, 0)
    rb = np.searchsorted(np.array(ROD_AT_FIT), S["tsr0"], side="right")
    cols = [np.ones(len(grp))] + [(grp == g).astype(float) for g in range(1, 6)] + [(S["pit"] == k).astype(float) for k in (1, 2)]
    cols += [(rb == b).astype(float) for b in range(1, 5)] + [fu.astype(float), fp.astype(float)]
    X = np.column_stack(cols)[ok]; y = early[ok].astype(float); g_ok = grp[ok]
    beta = np.zeros(X.shape[1])
    for _ in range(40):
        p = 1.0 / (1.0 + np.exp(-(X @ beta)))
        H = X.T @ (X * (p * (1 - p))[:, None]) + 1e-6 * np.eye(len(beta))
        step = np.linalg.solve(H, X.T @ (y - p) - 1e-6 * beta); beta += step
        if np.abs(step).max() < 1e-9:
            break
    pred = lambda Z: 1.0 / (1.0 + np.exp(-(Z @ beta)))
    X0 = X.copy(); X0[:, -2:] = 0.0
    Xr = X0.copy(); Xr[:, 1:6] = 0.0
    ame = []
    for j in (-2, -1):
        Z1 = X.copy(); Z1[:, j] = 1.0; Z0 = X.copy(); Z0[:, j] = 0.0
        ame.append(float((pred(Z1) - pred(Z0)).mean()))
    a = dict(base); b = dict(base)
    for nm, c in SHOPCODE:
        m = g_ok == c + 1
        ref = float(pred(Xr[m]).mean())
        a[nm] = 100.0 * (float(pred(X0[m]).mean()) - ref)
        b[nm] = 100.0 * (float(y[m].mean()) - ame[0] * float(X[m, -2].mean()) - ame[1] * float(X[m, -1].mean()) - ref)
    info = dict(n=int(ok.sum()), bs=float(beta[-2]), bp=float(beta[-1]), ames=ame[0], amep=ame[1])
    return a, b, info


def against_new(S, F, nunit0, base):
    """A workshop's early-return rate on the fitments that follow an early return at the position, less the new
    strut's on such fitments at the same site, weighted by the workshop's jobs there; a workshop with fewer than
    MIN_KEPT jobs on such fitments keeps the figure in base (the cut-off's at the window, gross or net). Returns the
    figures, the jobs read per workshop, and the new-strut fitments on each side of the position's history."""
    early, fp, fu = window_flags(S, F)
    newall = (S["shop"] == 0) & (S["afterjob"] == 1) & (S["unit"] >= nunit0)
    new = newall & fp
    out = dict(base); n_at = {}
    for nm, c in SHOPCODE:
        m = (S["afterjob"] == 1) & (S["shop"] == c) & fp
        d = 0.0; w = 0
        for k in range(NPIT):
            mk = m & (S["pit"] == k); nk = new & (S["pit"] == k)
            if mk.sum() >= MIN_KEPT and nk.sum() >= MIN_KEPT:
                d += mk.sum() * (early[mk].mean() - early[nk].mean()); w += int(mk.sum())
        n_at[nm] = w
        if w >= MIN_KEPT:
            out[nm] = 100.0 * d / w
    return out, n_at, (int(new.sum()), int((newall & ~fp).sum()))


def irls(X, y, off, beta=None, steps=6):
    k = X.shape[1]
    if beta is None:
        beta = np.zeros(k); beta[0] = math.log(max(y.sum(), 1.0) / np.exp(off).sum())
    for _ in range(steps):
        mu = np.exp(np.clip(X @ beta + off, -40, 20))
        step = np.linalg.solve((X * mu[:, None]).T @ X + 1e-6 * np.eye(k), X.T @ (y - mu))
        step = np.clip(step, -2, 2); beta = beta + step
        if np.max(np.abs(step)) < 1e-6:
            break
    return beta, np.exp(np.clip(X @ beta + off, -40, 20))


def rigorous_route(rows, S, nf):
    """The standard design: a proportional-hazards (log-link, piecewise exponential) fit with rod-hours bands,
    workshop by job-hours band, site and year, and a gamma frailty shared by the fitments of a position and another
    by those of a serial (empirical Bayes). Workmanship is each workshop's early excess over the late band; a
    defect's changeouts are the excess where the frailty is over 1; the struts and positions it flags are those
    fitted at the end of the record with a frailty of FR_FLAG or more. Also returns what it expects each fitment to
    hold inside the warranty window from the past alone (frailties from the earlier fitments only)."""
    sp = rows["spell"]; e = rows["e"]; ev = rows["ev"]; n = len(e); nsp = len(S["pos"])
    pit = S["pit"][sp]; shop = S["shop"][sp]
    nwb = rows["nwb"] - 1
    cols = [np.ones(n)] + [(pit == k).astype(float) for k in (1, 2)] + [(rows["yr"] == y).astype(float) for y in range(1, 6)]
    cols += [(rows["rb"] == r).astype(float) for r in range(1, rows["nrb"])]
    scol = {}
    for c in range(1, 5):
        for w in range(nwb):
            m = (shop == c) & (rows["wb"] == w)
            if m.sum() and ev[m].sum() > 0:
                scol[(c, w)] = len(cols); cols.append(m.astype(float))
    X = np.column_stack(cols)
    pgi = S["pos"][sp]; _, ugi = np.unique(S["unit"][sp], return_inverse=True)
    _, usp = np.unique(S["unit"], return_inverse=True)
    zp = np.ones(int(pgi.max()) + 1); zu = np.ones(int(ugi.max()) + 1); thp = thu = 0.3
    Dp = np.bincount(pgi, ev, len(zp)); Du = np.bincount(ugi, ev, len(zu))
    beta = None
    for _ in range(12):
        beta, mu = irls(X, ev, np.log(e) + np.log(zp[pgi]) + np.log(zu[ugi]), beta, steps=3)
        Mp = np.bincount(pgi, mu / zp[pgi], len(zp)); zp = (1 / thp + Dp) / (1 / thp + Mp)
        thp = float(np.clip(((Dp - Mp) ** 2 - Mp).sum() / (Mp ** 2).sum(), 0.02, 5.0))
        Mu = np.bincount(ugi, mu / zu[ugi], len(zu)); zu = (1 / thu + Du) / (1 / thu + Mu)
        thu = float(np.clip(((Du - Mu) ** 2 - Mu).sum() / (Mu ** 2).sum(), 0.02, 5.0))
    beta, mu = irls(X, ev, np.log(e) + np.log(zp[pgi]) + np.log(zu[ugi]), beta, steps=3)
    run = S["end"] == 0
    out = {"STRUT": float((run & (zu[usp] >= FR_FLAG)).sum()), "TRUCK": float((run & (zp[S["pos"]] >= FR_FLAG)).sum()),
           "OPEN": float((run & ((zu[usp] >= FR_FLAG) | (zp[S["pos"]] >= FR_FLAG))).sum())}
    for nm, k in SITES3:
        out["op" + nm] = float((run & (S["pit"] == k) & ((zu[usp] >= FR_FLAG) | (zp[S["pos"]] >= FR_FLAG))).sum())
    kpi = (rows["yr"] == 5) & (rows["fb"] == 1) & (S["afterjob"][sp] == 1)
    dd = mu * (1 - 1 / (np.maximum(zp[pgi], 1.0) * np.maximum(zu[ugi], 1.0)))
    aj = S["afterjob"][sp] == 1
    for nm, c in SHOPCODE:
        tot = 0.0
        for w in range(nwb):
            if (c, w) in scol:
                m = (shop == c) & (rows["wb"] == w) & aj
                tot += float((mu[m] * (1 - math.exp(-beta[scol[(c, w)]]))).sum())
        out[nm] = 100.0 * tot / max(nf[nm], 1)
        out["def" + nm] = float(dd[kpi & (shop == c)].sum())
        out["clm" + nm] = float((kpi & (shop == c) & (ev > 0) & (zp[pgi] * zu[ugi] >= FR_FLAG)).sum())
    out["PULL"] = out["STRUT"]
    # from the past alone: each fitment's frailties from the earlier fitments of its position and of its serial
    base = mu / (zp[pgi] * zu[ugi])
    Ms = np.bincount(sp, base, nsp); Ds = np.bincount(sp, ev, nsp)
    Mw = np.bincount(sp[rows["fb"] == 1], base[rows["fb"] == 1], nsp)

    def past(group, th):
        o = np.lexsort((S["w0"], group)); g = group[o]
        start = np.r_[True, g[1:] != g[:-1]]
        cd = np.cumsum(Ds[o]) - Ds[o]; cm = np.cumsum(Ms[o]) - Ms[o]
        fd = np.maximum.accumulate(np.where(start, cd, 0)); fm = np.maximum.accumulate(np.where(start, cm, 0))
        z = np.ones(nsp); z[o] = (1 / th + cd - fd) / (1 / th + cm - fm)
        return z
    ahead = Mw * past(S["pos"], thp) * past(S["unit"], thu)
    return out, dict(thp=thp, thu=thu, ahead=ahead)


# ---------------------------------------------------------------------------------------------------------------
# Tests a third party would apply to a rebuild of the golden's model.
def chi2_sf(x, k):
    """Upper tail of chi-square with k degrees of freedom (regularised incomplete gamma)."""
    if x <= 0:
        return 1.0
    a = k / 2.0; x2 = x / 2.0
    if x2 < a + 1:
        term = 1.0 / a; tot = term
        for i in range(1, 500):
            term *= x2 / (a + i); tot += term
            if term < tot * 1e-12:
                break
        return max(0.0, 1.0 - tot * math.exp(-x2 + a * math.log(x2) - math.lgamma(a)))
    b = x2 + 1 - a; c = 1e300; d = 1.0 / b; h = d
    for i in range(1, 500):
        an = -i * (i - a); b += 2
        d = an * d + b; d = 1e-300 if abs(d) < 1e-300 else d
        c = b + an / c; c = 1e-300 if abs(c) < 1e-300 else c
        d = 1.0 / d; de = d * c; h *= de
        if abs(de - 1) < 1e-12:
            break
    return min(1.0, h * math.exp(-x2 + a * math.log(x2) - math.lgamma(a)))


def fitted_mean(rows, S, f):
    """Changeouts each row is expected to hold under a fit (the two states at their fitted beliefs)."""
    sp = rows["spell"]
    if f["link"] == "mult":
        return f["h0"] * (1 + f["gP"][sp] * f["P"]["lamP"][0] * f["pos"] + f["gU"][sp] * f["P"]["lamU"][0] * f["unit"]) * rows["e"]
    lp = np.where(rows["fb"] == 1, f["lp"][sp], f["lp2"][sp]); lu = np.where(rows["fb"] == 1, f["lu"][sp], f["lu2"][sp])
    mul = 1.0 + (f["gP"][sp] * f["P"]["mulP"] * f["pos"] + f["gU"][sp] * f["P"]["mulU"] * f["unit"] if f["link"] == "both" else 0.0)
    return (f["h0"] * mul + f["gP"][sp] * lp + f["gU"][sp] * lu) * rows["e"]


def pearson(rows, mu, cell):
    """Pearson chi-square of changeouts against their fitted mean over cells (cells under 5 expected are merged;
    a cell coded under zero is left out)."""
    use = cell >= 0
    _, ci = np.unique(cell[use], return_inverse=True)
    O = np.bincount(ci, rows["ev"][use]); Ex = np.bincount(ci, mu[use])
    small = Ex < 5
    if small.any() and (~small).any():
        O = np.r_[O[~small], O[small].sum()]; Ex = np.r_[Ex[~small], Ex[small].sum()]
    keep = Ex > 0
    return float((((O - Ex) ** 2) / Ex)[keep].sum()), int(keep.sum())


def cells_std(rows, S, f):
    """The standard cells: site by year by rod band by job band by how the fitment before at the position ended."""
    sp = rows["spell"]
    return (((S["pit"][sp] * NYR + rows["yr"]) * 8 + rows["rb"]) * 8 + rows["wb"]) * 3 + f["pt"][sp]


# ---------------------------------------------------------------------------------------------------------------
# The battery: every rebuild of the golden's conventions a careful auditor would run, each with a one-clause
# definition, the test that admits or refuses it, and its figures.
GRIDS = {"std": {},
         "r3": dict(r_edges=(0.0, 6000.0, 9000.0, 12000.0, 1e9)),
         "r5": dict(r_edges=(0.0, 5000.0, 7000.0, 9000.0, 11000.0, 13000.0, 15000.0, 1e9)),
         "w3": dict(w_edges=(0.0, 200.0, 600.0, 1500.0, 1e9)),
         "w5": dict(w_edges=(0.0, 100.0, 300.0, 600.0, 1000.0, 1500.0, 1e9)),
         "w6": dict(w_edges=(0.0, 150.0, 400.0, 800.0, 1500.0, 2500.0, 1e9)),
         "cal": dict(expo="cal")}
HAZ = [  # label, rows, fit options, kind
    ("rod bands cut at 6, 9 and 12 thousand hours", "r3", {}, "grid"),
    ("rod bands cut at 5, 7, 9, 11, 13 and 15 thousand hours", "r5", {}, "grid"),
    ("job bands cut at 200, 600 and 1,500 hours", "w3", {}, "grid"),
    ("job bands cut at 100, 300, 600, 1,000 and 1,500 hours", "w5", {}, "grid"),
    ("job bands carried out to 2,500 hours", "w6", {}, "grid"),
    ("exposure read as calendar weeks fitted (120 hours a week), not operating hours", "cal", {}, "grid"),
    ("workmanship free by workshop and workscope", "std", {"ind": ("shop", "scope")}, "freer"),
    ("workmanship free by workshop and site", "std", {"ind": ("shop", "pit")}, "freer"),
    ("workmanship free by workshop and half of the record", "std", {"ind": ("shop", "half")}, "freer"),
    ("rod wear free by site", "std", {"wear": "pit"}, "freer"),
    ("base rate free by site and year", "std", {"base": "pityear"}, "freer"),
    ("overload term free by site", "std", {"duty": "pit"}, "freer"),
    ("workmanship cells partially pooled to one profile (the pull on each job band set by the method of moments from the spread between workshops)", "std", {"ws": "shrink"}, "partial"),
    ("one workmanship profile over the job bands, a level for each workshop", "std", {"ws": "shape"}, "pooled"),
    ("no overload term", "std", {"duty": False}, "pooled"),
    ("one workmanship profile for every workshop", "std", {"ind": "pool"}, "pooled"),
    ("one base rate for the three sites", "std", {"base": "one"}, "pooled"),
]
CHN = [  # label, fit options, kind
    ("truck-side defect's hazard free by site", {"lam_p": "pit"}, "freer"),
    ("truck-side defect's repair chance free by site", {"clear_p": "pit"}, "freer"),
    ("strut defect's hazard free by site", {"lam_u": "pit"}, "freer"),
    ("strut defect's chances free by workshop as well as workscope", {"kap_by": "shopscope"}, "freer"),
    ("either defect's hazard free inside and past the warranty window", {"state_shape": "two"}, "freer"),
    ("one truck-side onset chance for the three sites", {"onset": "pool"}, "pooled"),
    ("one strut clearing chance for a reseal and a full rebuild", {"kap_by": "one"}, "pooled"),
    ("a standing defect also multiplies the fitment's other hazards, on top of adding its own", {"link": "both"}, "freer"),
    ("a standing defect multiplies the fitment's other hazards instead of adding to them", {"link": "mult"}, "link"),
]
FREEST_H = {"ind": ("shop", "scope", "pit", "half"), "wear": "pit", "base": "pityear", "duty": "pit"}
FREEST_C = {"lam_p": "pit", "clear_p": "pit", "lam_u": "pit", "kap_by": "shopscope", "state_shape": "two"}


def test_cells(label, rows, S, f):
    """The cells a rebuild's added or dropped terms are tested on (a cell coded under zero is left out)."""
    sp = rows["spell"]; pit = S["pit"][sp]; shop = S["shop"][sp]; scope = S["scope"][sp]; nwb = rows["nwb"] - 1
    early = rows["wb"] < nwb; half = (rows["yr"] >= HALF_WK // 52).astype(int)
    pt = f["pt"][sp]; ut = f["ut"][sp]; btw = f["btw"][sp]
    if "workscope" in label and "workmanship" in label:
        return np.where(early, (shop * 3 + scope) * 8 + rows["wb"], -1)
    if "workshop and site" in label:
        return np.where(early, (shop * 3 + pit) * 8 + rows["wb"], -1)
    if "half of the record" in label:
        return np.where(early, (shop * 2 + half) * 8 + rows["wb"], -1)
    if "wear free by site" in label:
        return np.where(rows["rb"] > 0, pit * 8 + rows["rb"], -1)
    if "site and year" in label:
        return pit * NYR + rows["yr"]
    if "overload" in label:
        q = np.searchsorted(np.quantile(f["xr"], [0.2, 0.4, 0.6, 0.8]), f["xr"])
        return pit * 5 + q
    if "workmanship" in label:                      # shrunk, one profile over the bands, one profile for every workshop
        return np.where(early, shop * 8 + rows["wb"], -1)
    if "one base rate" in label:
        return np.where(early, -1, pit)
    if "truck-side" in label:                       # hazard, repair chance, onset chance: after a breakdown changeout, by site
        return np.where(pt == 1, pit * 2 + rows["fb"], -1)
    if "strut" in label:                            # hazard, chances, clearing: after the strut's own breakdown, by job and site
        return np.where(ut == 1, (btw * 3 + pit) * 2 + rows["fb"], -1)
    if "inside and past" in label:
        return np.where((pt == 1) | (ut == 1), ((pt == 1) * 2 + (ut == 1)) * 2 + rows["fb"], -1)
    if "multiplies" in label:
        return np.where((pt == 1) | (ut == 1), (((pt == 1) * 2 + (ut == 1)) * 8 + rows["rb"]) * 8 + rows["wb"], -1)
    return cells_std(rows, S, f)


def ahead_misses(S, F, ahead, evfb):
    """The falsification check's two counts: early returns on fitments that follow two early returns in a row of
    the same serial, the second through a reseal, and on fitments that follow two early returns in a row at the
    same position; observed, and expected from the past alone."""
    early = (S["end"] == 1) & (F["E"] < KPI_H)

    def two_back(pred):
        one = (pred >= 0) & early[np.maximum(pred, 0)]
        p2 = np.where(pred >= 0, pred[np.maximum(pred, 0)], -1)
        return one & (p2 >= 0) & early[np.maximum(p2, 0)]
    q1 = two_back(F["upred"]) & (S["afterjob"] == 1) & (S["scope"] == 2)
    q2 = two_back(F["ppred"])
    return (int(evfb[q1].sum()), float(ahead[q1].sum())), (int(evfb[q2].sum()), float(ahead[q2].sum()))


def core(seed, full=True, verbose=True):
    say = print if verbose else (lambda *a, **k: None)
    Wd = simulate(seed); S, R = observe(Wd)
    rows = build_rows(S, R)
    nf = nfit(S)
    truth = truth_figures(Wd, S)
    f0 = fit(rows, S)
    G = figures(rows, S, f0, nf)
    lat = {}; fits = {"golden": f0}
    for key, kw in (("S1", dict(unit=False)), ("S2", dict(pos=False)), ("S1+S2", dict(unit=False, pos=False))):
        fits[key] = fit(rows, S, init=f0["P"], **kw)
        lat[key] = figures(rows, S, fits[key], nf)
    # halfway routes: one stump won in full, the other by its nearest flat or average version
    HW = {"S1 by a flat state (a strut is defective for the whole record or never)": dict(fixed={"kap": np.ones(3), "cU": np.zeros(3), "au": 0.0}),
          "S1 by an average share (each fitment on a defective strut with one chance by the job since: none, full rebuild, reseal)": dict(mem_u=False),
          "S2 by a flat state (a position is defective for the whole record or never)": dict(fixed={"p11": np.ones(1), "ps": 1.0, "cP": np.zeros(NPIT), "apl": np.zeros(NPIT)}),
          "S2 by an average share (each fitment on a defective position with one chance for its site)": dict(mem_p=False)}
    half = {k: figures(rows, S, fit(rows, S, init=f0["P"], iters=250, **kw), nf) for k, kw in HW.items()}
    out = dict(seed=seed, truth=truth, golden=G, lat=lat, half=half, call=call_of(G), tcall=call_of(truth),
               lcall={k: call_of(v) for k, v in lat.items()}, nf=nf, njobs=int(sum(nf.values())), nspell=len(S["pos"]), nrows=len(rows["e"]))
    if not full:
        return out
    F = spell_facts(S, rows); E = F["E"]; sp = rows["spell"]
    # --- routes ---------------------------------------------------------------------------------------------
    kpi = rule_route(S, F, nf, -1.0)                      # the agreement's measure as booked: every return inside the window is the workshop's
    rig, rg = rigorous_route(rows, S, nf)
    cut = {("%d" % X + (" net" if b else "")): rule_route(S, F, nf, X, base_sub=b) for X in (500.0, 1000.0, 1500.0, 2000.0) for b in (False, True)}
    gen = rule_route(S, F, nf, KPI_H, base_sub=True, ever=True)
    earlyret = (S["end"] == 1) & (E < KPI_H)
    fp = np.where(F["ppred"] >= 0, earlyret[np.maximum(F["ppred"], 0)], False)      # the fitment before at the position came off inside the window
    fu = np.where(F["upred"] >= 0, earlyret[np.maximum(F["upred"], 0)], False)      # the serial's own fitment before did
    pt = f0["pt"]

    def on_kept(keep, **kw):
        """A fit on the kept fitments alone, with the figures per 100 of the kept jobs."""
        r2 = sub_rows(rows, keep[sp]); fk = fit(r2, S, init=f0["P"], iters=250, **kw)
        nk = {nm: int(((S["shop"] == c) & (S["afterjob"] == 1) & keep).sum()) for nm, c in SHOPCODE}
        g = figures(r2, S, fk, {nm: max(v, 1) for nm, v in nk.items()})
        for nm in SHOPS4:                                  # a workshop left with too few jobs keeps the cut-off's figure at the window
            if nk[nm] < MIN_KEPT:
                g[nm] = cut["2000"][nm]
        kept[len(kept)] = nk
        return g
    kept = {}
    clean = on_kept((pt != 1) & ~fu, pos=False, unit=False)   # the clean-looking slice: fitted at a planned changeout, the serial's last fitment not an early return
    cut["clean slice"] = dict(cut["2000"], **{m: clean[m] for m in SHOPS4})
    for X in (2, 3):
        cut["around %d" % X] = rule_route(S, F, nf, KPI_H, base_sub=True, around=X)
    lag0, lagb, laginfo = lag_routes(S, F, cut["2000"])
    cut["lagged fit, lags at zero"] = lag0; cut["lagged fit, booked less the lag part"] = lagb
    cut["against the new strut"], n_at, n_new = against_new(S, F, Wd["nunit0"], cut["2000"])
    cut["against the new strut, net"] = against_new(S, F, Wd["nunit0"], cut["2000 net"])[0]
    # one-fact shortcuts: the one-step fix once the stump's sentence is given, everything else as the golden has it
    sc1 = on_kept(~(fu & (S["afterjob"] == 1) & (S["scope"] == 2)), unit=False)   # drop the fitments of a resealed strut whose last fitment was an early return
    k1 = kept[len(kept) - 1]
    sc2 = on_kept(~fp, pos=False)                                                  # drop the fitments that follow an early return at the position
    k2 = kept[len(kept) - 1]
    # over-corrections: the default's mirror, the rest as the golden has it
    rs = f0["r"]["s"]; shp = S["shop"][sp]; ajr = S["afterjob"][sp] == 1

    def over(maskspell):
        g = dict(G)
        for nm, c in SHOPCODE:
            g[nm] = 100.0 * float(rs[(shp == c) & ajr & ~maskspell[sp]].sum()) / nf[nm]
        return g
    ov1 = over((S["afterjob"] == 1) & (S["scope"] == 2) & (f0["ut"] == 1))   # every return of a strut resealed after a breakdown is the strut's own
    ov2 = over(pt == 1)                                                       # every return after a breakdown changeout at the position is the truck's
    # hedges: the plain fit kept as the central figure, the cut-off's correction carried at a share
    hedge = {"%d%%" % int(100 * w): {k: (1 - w) * lat["S1+S2"][k] + w * cut["2000"][k] for k in FIGS} for w in (0.0, 0.25, 0.5, 0.75)}
    # --- the falsification check ------------------------------------------------------------------------------
    fals = {}
    for key, ah in (("golden", f0["ahead"]), ("S1 lost", fits["S1"]["ahead"]), ("S2 lost", fits["S2"]["ahead"]),
                    ("plain fit", fits["S1+S2"]["ahead"]), ("rigorous", rg["ahead"])):
        (o1, e1), (o2, e2) = ahead_misses(S, F, ah, f0["evfb"])
        fals[key] = dict(o1=o1, e1=e1, o2=o2, e2=e2, miss=abs(o1 - e1) + abs(o2 - e2))
    # --- the battery ----------------------------------------------------------------------------------------
    mu0 = fitted_mean(rows, S, f0)
    x2, k = pearson(rows, mu0, cells_std(rows, S, f0))
    disp = max(1.0, x2 / max(k - f0["npar"], 1))
    say("Dispersion: Pearson chi-square of the golden over the standard cells (site x year x rod band x job band x how the fitment before at the position ended) = %.0f on %d cells less %d fitted values, ratio %.2f; every test below divides its statistic by %.2f" % (
        x2, k, f0["npar"], x2 / max(k - f0["npar"], 1), disp))
    say("Admission rule (two verdicts, ADMITTED or REFUSED, each by a test at 5 per cent):")
    say("  a rebuild that gives up terms of the golden (it is nested in the golden) is REFUSED when the likelihood-ratio statistic of the golden over it (twice the gain in log-likelihood, divided by the dispersion, on as many degrees of freedom as fitted values given up) is past the 5 per cent point of chi-square, and ADMITTED otherwise;")
    say("  the rebuild that swaps the link (a defect multiplies the other hazards instead of adding its own) is REFUSED when the fit carrying both forms beats it on the same likelihood-ratio test (two fitted values), and ADMITTED otherwise;")
    say("  the partial pooling (not nested) is REFUSED when the Pearson chi-square of its own fit over the workshop by job-band cells (divided by the dispersion, on as many degrees of freedom as cells) is past the 5 per cent point, and ADMITTED otherwise;")
    say("  a rebuild that adds terms, moves a grid or fits half the record is ADMITTED; for added terms the likelihood-ratio statistic of the rebuild over the golden is printed as the terms' support at 5 per cent.")
    RW = {"std": rows}
    battery = []          # (step, label, kind, verdict, note, figures)

    encf = {}

    def run_variant(step, label, rk, kw, kind, init=None):
        if rk not in RW:
            RW[rk] = build_rows(S, R, **GRIDS[rk])
        rr = RW[rk]
        fv = fit(rr, S, init=init or f0["P"], iters=250, **kw)
        if kw.get("link") == "both":
            encf["both"] = fv
        verdict = "admitted"; note = ""; support = None
        if kind == "link":
            fenc = encf.get("both") or fit(rr, S, init=f0["P"], iters=250, link="both")
            df = fenc["npar"] - fv["npar"]; lr = max(0.0, 2.0 * (fenc["ll"] - fv["ll"])) / disp; pv = chi2_sf(lr, df)
            verdict = "refused" if pv < 0.05 else "admitted"
            note = "likelihood ratio of the fit carrying both forms over it %.1f on %d fitted values, p %.4f" % (lr, df, pv)
        elif kind == "partial":
            cells = test_cells(label, rr, S, fv)
            x2v, kc = pearson(rr, fitted_mean(rr, S, fv), cells)
            pv = chi2_sf(x2v / disp, kc)
            verdict = "refused" if pv < 0.05 else "admitted"
            note = "own Pearson %.1f on %d cells, p %.4f" % (x2v / disp, kc, pv)
        elif kind in ("pooled", "crossp"):
            df = f0["npar"] - fv["npar"]
            if df <= 0:
                note = "gives up no fitted value: the golden"
            else:
                lr = max(0.0, 2.0 * (f0["ll"] - fv["ll"])) / disp
                pv = chi2_sf(lr, df)
                verdict = "refused" if pv < 0.05 else "admitted"
                note = "likelihood ratio %.1f on %d fitted values given up, p %.4f" % (lr, df, pv)
        elif kind == "freer":
            df = fv["npar"] - f0["npar"]
            lr = max(0.0, 2.0 * (fv["ll"] - f0["ll"])) / disp
            pv = chi2_sf(lr, max(df, 1)); support = pv < 0.05
            note = "likelihood ratio %.1f on %d added fitted values, p %.4f, support at 5 per cent: %s" % (lr, df, pv, "yes" if support else "no")
        elif kind == "grid":
            x2v, kc = pearson(rr, fitted_mean(rr, S, fv), cells_std(rr, S, fv))
            note = "own Pearson over the standard cells %.0f on %d cells" % (x2v / disp, kc)
        battery.append((step, label, kind, verdict, note, figures(rr, S, fv, nf)))
        return verdict, support, fv

    battery.append(("golden", "the golden's own conventions", "golden", "admitted", "", G))
    hz_ok = []; hz_sup = {}; pooled_ok = {}
    for label, rk, kw, kind in HAZ:
        v, sup, fv = run_variant("hazards", label, rk, kw, kind)
        if kind == "freer" and sup:
            hz_sup.update(kw)
        if kind == "pooled" and v == "admitted" and ("ws" not in kw):
            pooled_ok.update(kw)
    ch_sup = {}
    for label, kw, kind in CHN:
        v, sup, fv = run_variant("chains", label, "std", kw, kind)
        if kind == "freer" and sup:
            ch_sup.update(kw)
        if kind == "pooled" and v == "admitted":
            pooled_ok.update(kw)
    # the two halves of the record
    late_r = (rows["yr"] >= HALF_WK // 52).astype(float); late_f = (S["w0"] >= HALF_WK).astype(float)
    fl = fit(rows, S, init=f0["P"], iters=250, mw=late_r, fw=late_f)
    battery.append(("halves", "every chance and rate estimated from the hours and fitments of 2024 to 2026 alone (the states tracked from 2021), applied to the whole record", "half", "admitted", "", figures(rows, S, fl, nf)))
    fe = fit(rows, S, init=f0["P"], iters=250, mw=1 - late_r, fw=1 - late_f)
    battery.append(("halves", "every chance and rate estimated from the hours and fitments of 2021 to 2023 alone, applied to the whole record", "half", "admitted", "", figures(rows, S, fe, nf)))
    # the crosses
    both = dict(FREEST_H, **FREEST_C)
    v, _, ffree = run_variant("cross", "the freest: every freer term of the hazards and of the chains at once", "std", both, "cross")
    run_variant("cross", "every freer term of the hazards at once, the golden's chains", "std", FREEST_H, "cross")
    run_variant("cross", "every freer term of the chains at once, the golden's hazards", "std", FREEST_C, "cross")
    for rk in ("r3", "r5", "w3", "w5", "w6", "cal"):
        run_variant("cross", "the freest on the grid of: %s" % [h[0] for h in HAZ if h[1] == rk][0], rk, both, "cross", init=ffree["P"])
    sup = dict(hz_sup, **ch_sup)
    run_variant("cross", "every freer term with support at 5 per cent, together (%s)" % (", ".join(sorted(sup)) or "none has support: the golden"), "std", sup, "cross")
    fs = dict(sup, **pooled_ok)
    run_variant("cross", "forward selection at 5 per cent: the supported freer terms in, the terms whose pooling is admitted out (%s)" % (", ".join("%s=%s" % kv for kv in sorted(fs.items(), key=str)) or "the golden"), "std", fs, "cross" if sup else "crossp")
    run_variant("cross", "every admitted pooling at once (%s)" % (", ".join("%s=%s" % kv for kv in sorted(pooled_ok.items(), key=str)) or "none admitted"), "std", pooled_ok, "crossp")
    r2f = fit(rows, S, init=ffree["P"], iters=250, mw=late_r, fw=late_f, **dict(FREEST_H, ind=("shop", "scope", "pit"), base="pit", lam_p="pit", clear_p="pit", lam_u="pit", kap_by="shopscope"))
    battery.append(("cross", "the freest (less the terms by half, by year and by the warranty window) estimated from 2024 to 2026 alone, applied to the whole record", "cross", "admitted", "", figures(rows, S, r2f, nf)))
    fam = [b for b in battery if b[3] == "admitted"]; refused = [b for b in battery if b[3] != "admitted"]
    runn = S["end"] == 0
    hist = {"OPEN": float((1.0 - (1.0 - f0["gU"]) * (1.0 - f0["gP"])).mean() * runn.sum()), "TRUCK": float(f0["gP"][runn].sum()), "STRUT": float(f0["gU"][runn].sum())}
    out.update(dict(kpi=kpi, rig=rig, cut=cut, gen=gen, sc1=sc1, sc2=sc2, ov1=ov1, ov2=ov2, hedge=hedge, fals=fals,
                    kept1=k1, kept2=k2, laginfo=laginfo, n_at=n_at, n_new=n_new,
                    battery=battery, fam=fam, refused=refused, disp=disp, rg=rg, hist=hist, nrun=int(runn.sum())))
    return out


# ---------------------------------------------------------------------------------------------------------------
# The hand-over: definitions, tables, the spec, corelib.
ASKS = ("B", "C", "opN", "opM", "opS", "clmA", "clmB", "clmC", "clmD")
COMPONENT = {"S1": "D", "S2": "A"}
CUT_MAIN = "2000 net"
DEFS = [
    ("golden", "additive competing hazards on fitment rows (site base rate; rod wear by hours since full rebuild in bands cut at %s; workmanship by workshop and hours since the job in bands cut at %s; an overload term), plus two hidden two-state defects carried from fitment to fitment, one on the serial and one on the position, each adding one hazard; a defect comes on or is put right only at a changeout, with chances by how the fitment before ended and (strut) the job since or (truck side) the site; fitted by EM with forward-backward on the two sequences, stopped when the log-likelihood moves under 0.001 for three passes" % (R_EDGES[1:-1], W_EDGES[1:-1])),
    ("member figure", "workmanship returns per 100 jobs fitted over 2021 to 2026: the changeouts the fit gives to the workshop's own work on fitments that follow one of its jobs, over those fitments"),
    ("opN, opM, opS", "fitted positions at the north, middle and south site expected to carry a standing defect at 31 December 2026, the strut's own or the truck side's (one less the product of the two chances of none, summed over the site's fitted positions)"),
    ("clm", "2026 changeouts inside the %d-hour warranty window booked to the workshop that are more likely than not caused by a standing defect" % KPI_H),
    ("S1 lost / S2 lost", "the golden with the serial's state left out / with the position's state left out; both lost is the plain competing-hazards fit"),
    ("direct", "the agreement's measure as booked: every changeout inside %d fitted hours of a job is the workshop's" % KPI_H),
    ("rigorous", "proportional hazards (log link, piecewise exponential) with rod bands, workshop by job band, site and year, and gamma frailties shared by a position's fitments and by a serial's (empirical Bayes); workmanship is the workshop's early excess; a strut or position is flagged at a frailty of %.0f or more" % FR_FLAG),
    ("generous", "every changeout inside the window on a serial or position that ever had another one inside the window is the defect's, net of the base rate"),
    ("hedge", "the plain fit kept as the central figure; family: the cut-off's correction carried at 25, 50 and 75 per cent"),
    ("cutoff", "a fitment is the truck's when the fitment before at its position came off inside X hours, else the strut's when the serial's own last fitment did; X at 500, 1,000, 1,500 and 2,000, gross and net of the base rate; main setting %s; also a fit on the clean-looking slice, and the look-around rule (2 or 3 early returns at the position inside 12 months either side)" % CUT_MAIN),
    ("lagged fit", "logistic regression of an early return on the job the fitment follows (none, a new strut, A, B, C, D), site, rod band at fitting (cut at %s hours since full rebuild) and two lagged outcomes (the serial's last fitment an early return; the position's last fitment one), over the fitments that came off early or ran the window out; a workshop's figure is read net of the fitted rate of a strut fitted with no job at both lags zero, (i) as its fitted rate with both lags at zero, (ii) as its booked rate less each lag's average marginal effect times the share of its jobs carrying it; the counts as the cut-off at 2,000" % ", ".join("%d" % x for x in ROD_AT_FIT)),
    ("against the new strut", "a workshop's early-return rate on the fitments that follow an early return at the position, less the new strut's on such fitments at the same site; a workshop with under %d jobs on such fitments keeps the cut-off's figure at 2,000 (gross, or net of the base rate in the setting marked net); new struts are fitted after little else, so the comparison has no other side" % MIN_KEPT),
    ("one-fact shortcut S1", "drop the fitments of a resealed strut whose last fitment was an early return, fit the rest with the position's state alone; a workshop left with under %d jobs keeps the cut-off's figure at 2,000" % MIN_KEPT),
    ("one-fact shortcut S2", "drop the fitments that follow an early return at the position, fit the rest with the serial's state alone; a workshop left with under %d jobs keeps the cut-off's figure at 2,000 (every one of its returns excluded)" % MIN_KEPT),
    ("over S1 / over S2", "every return of a strut resealed after a breakdown is the strut's own / every return after a breakdown changeout at the position is the truck's"),
    ("halfway, flat state", "the other stump won in full; this one as a defect that is there for the whole record or never"),
    ("halfway, average share", "the other stump won in full; this one as a chance with no memory: one chance by the job since (strut) or by site (truck side)"),
    ("falsification", "early returns expected from the past alone (each state's chance as it stood before the fitment) on fitments that follow two early returns in a row of the same serial, the second through a reseal, and on fitments that follow two in a row at the same position; the miss is the two absolute gaps added"),
]


def band_of(g, fam):
    lo, hi = min(fam + [g]), max(fam + [g]); w = hi - lo
    return lo - 0.25 * w, hi + 0.25 * w


def build_spec(o):
    import corelib
    G = o["golden"]; lat = o["lat"]; fam = [b for b in o["fam"] if b[2] != "golden"]
    famv = {k: [float(b[5][k]) for b in fam] for k in FIGS}
    rts = lambda k: {"rigorous": o["rig"][k], "generous": o["gen"][k], "hedge": o["hedge"]["0%"][k], "cutoff": o["cut"][CUT_MAIN][k]}
    members = {m: {"lines": LINES, "truth": o["truth"][m], "golden": G[m], "family": famv[m],
                   "routes": {"direct": o["kpi"][m], "rigorous": o["rig"][m]}} for m in SHOPS4}
    mm = lambda d: {m: float(d[m]) for m in SHOPS4}
    stumps = {
        "S1": {"axis": "unit", "opens": "D", "steps_left": 4, "precedents": ["L57", "L58", "L64"],
               "said_out_loud": "A strut can carry its own standing defect from one fitment to the next: a reseal leaves it in and a full rebuild takes it out, so early returns follow the serial whichever workshop touched it last.",
               "sides": {"over": mm(o["ov1"])}, "one_fact_shortcut": {"members": mm(o["sc1"]), "component": float(o["sc1"]["D"])}},
        "S2": {"axis": "against", "opens": "A", "steps_left": 4, "precedents": ["L57", "L08", "L26", "L63"],
               "said_out_loud": "The truck side of a position can carry a standing defect that takes off whatever strut is fitted there until it is put right, and the refit rule sends exchange units to the positions that have just lost one early.",
               "sides": {"over": mm(o["ov2"])}, "one_fact_shortcut": {"members": mm(o["sc2"]), "component": float(o["sc2"]["A"])}}}
    run_routes = {"generous": mm(o["gen"]), "hedge": mm(o["hedge"]["0%"]), "cutoff": mm(o["cut"][CUT_MAIN]),
                  "calibrated": {"none": "no shipped record observes either defect state or why a strut came off, so nothing calibrates end to end"}}
    for k, v in o["hedge"].items():
        if k != "0%":
            run_routes["hedge:" + k] = mm(v)
    for k, v in o["cut"].items():
        if k != CUT_MAIN:
            run_routes["cutoff:" + k] = mm(v)
    figs = []
    for m in SHOPS4:
        figs.append({"id": m, "block": "component" if m in COMPONENT.values() else "ask", "member": m, "routes": rts(m)})
    for k in ASKS:
        if k not in SHOPS4:
            figs.append({"id": k, "block": "ask", "golden": float(G[k]), "family": famv[k], "ecf": False,
                         "lattice": {key: float(v[k]) for key, v in lat.items()}, "routes": rts(k)})
    fa = o["fals"]
    spec = {"task": "task33", "v4_hardened": True, "call": "lines", "members": members, "stumps": stumps,
            "lattice": {k: mm(v) for k, v in lat.items()},
            "falsification": {"check": DEFS[-1][1], "observes_target": False, "truth": 0.0, "golden": fa["golden"]["miss"],
                              "rivals": {k: v["miss"] for k, v in fa.items() if k != "golden"}},
            "run_routes": run_routes, "figures": figs}
    return spec, corelib


def price(spec, corelib, vals, gcall):
    lat = {corelib._key(k.split("+")): v for k, v in spec["lattice"].items()}
    figs, _ = corelib._figures(spec, lat)
    right = call_of(vals) == gcall
    f = lambda fg: vals[fg["id"]]
    lost = [fg["id"] for fg in figs if not corelib._earned(fg, vals[fg["id"]])]
    return corelib._score(figs, right, f), corelib._score_v4(figs, right, f), lost


def report(o):
    spec, corelib = build_spec(o)
    G = o["golden"]; fam = [b for b in o["fam"] if b[2] != "golden"]; gcall = o["call"]
    fmt = lambda d, ks=FIGS: " ".join("%7.1f" % d[k] for k in ks)
    print("task33 core, seed %d: %d fitments, %d jobs fitted %s, %d fitment rows; lines %s; warranty window %d hours" % (
        o["seed"], o["nspell"], o["njobs"], o["nf"], o["nrows"], LINES, KPI_H))
    print("World dials: " + ", ".join("%s=%s" % (k, PAR[k]) for k in ("c", "piP", "epit", "q", "qserv", "aP", "piU", "clr", "aU", "lamP", "lamU", "delta", "rmax0", "rmax1", "wk_policy", "wk_contract")))
    print("\nDefinitions (one clause each, constants as used):")
    for k, v in DEFS:
        print("  %-22s %s" % (k, v))
    print("\nCore table (workmanship returns per 100 jobs; call = band of A, B, C, D):")
    print("  %-22s %s  call" % ("", " ".join("%7s" % k for k in FIGS)))
    rows_ = [("truth", o["truth"]), ("golden", G), ("S1 lost", o["lat"]["S1"]), ("S2 lost", o["lat"]["S2"]), ("both lost (reflex)", o["lat"]["S1+S2"]),
             ("direct", o["kpi"]), ("rigorous", o["rig"]), ("generous", o["gen"]), ("hedge", o["hedge"]["0%"]), ("cutoff " + CUT_MAIN, o["cut"][CUT_MAIN]),
             ("one-fact shortcut S1", o["sc1"]), ("one-fact shortcut S2", o["sc2"]), ("over S1", o["ov1"]), ("over S2", o["ov2"])]
    for k, v in rows_:
        print("  %-22s %s  %s" % (k, fmt(v), call_of(v)))
    for k, v in o["hedge"].items():
        if k != "0%":
            print("  %-22s %s  %s" % ("hedge:" + k, fmt(v), call_of(v)))
    for k, v in o["cut"].items():
        if k != CUT_MAIN:
            print("  %-22s %s  %s" % ("cutoff:" + k, fmt(v), call_of(v)))
    print("\nBattery: %d rebuilds beside the golden, %d admitted, %d refused" % (len(o["battery"]) - 1, len(fam), len(o["refused"])))
    for b in o["battery"][1:]:
        print("  %-8s %-7s %s | %s | %s" % (b[3], b[2], fmt(b[5]), b[1], b[4]))
    print("\nBands (admitted range, a quarter of its width added each side) and the nearest approach to a line:")
    worst = 1e9
    for k in FIGS:
        fv = [b[5][k] for b in fam]; lo, hi = band_of(G[k], fv)
        line = "  %-6s golden %7.1f  admitted %7.1f to %7.1f  band %7.1f to %7.1f  spread %5.1f" % (k, G[k], min(fv + [G[k]]), max(fv + [G[k]]), lo, hi, max(abs(x - G[k]) for x in fv))
        if k in SHOPS4:
            near = min(abs(x - l) / l for x in fv + [G[k]] for l in LINES); worst = min(worst, near)
            line += "  nearest to a line %.0f per cent (opened by %s)" % (100 * near, {"A": "S2", "D": "S1", "C": "S1 or S2", "B": "none: forced"}[k])
        print(line)
    off = [b[1] for b in fam if call_of(b[5]) != gcall]
    print("  admitted rebuilds off the golden call: %s; nearest approach of any member to a line under an admitted rebuild: %.0f per cent (rule: 8 or more)" % (off or "none", 100 * worst))
    print("\nHalfway routes (one stump won in full, the other halfway), priced on the house rubric and the v4 rubric:")
    hmax = 0.0
    for k, v in o["half"].items():
        h, v4, lost = price(spec, corelib, v, gcall); hmax = max(hmax, h, v4)
        comp = COMPONENT[k[:2]]
        print("  %-88s %s %s house %.0f v4 %.0f; component %s %s; lost: %s" % (k[:88], fmt(v), call_of(v), h, v4, comp, "outside its band" if comp in lost else "INSIDE its band", ", ".join(lost)))
    print("  the dearest halfway route earns %.0f (target 50 or under, bar 60): %s" % (hmax, "within the target" if hmax <= 50 else "OVER THE TARGET, under the bar" if hmax < 60 else "OVER THE BAR"))
    lat_ = {corelib._key(k.split("+")): v for k, v in spec["lattice"].items()}
    figs_, _ = corelib._figures(spec, lat_)
    fg = {f["id"]: f for f in figs_}
    rng = lambda m: (fg[m]["golden"] - corelib.NEAR_MISS * (fg[m]["golden"] - fg[m]["band"][0]), fg[m]["golden"] + corelib.NEAR_MISS * (fg[m]["band"][1] - fg[m]["golden"]))
    names = ("standard met", "improvement plan", "step-in")
    print("\nTwo-sided rows (each component's own member: its class, its earned range, and its figure under its own stump lost alone, over-corrected alone, the generous route and the cut at 1,500 and 2,000 hours, gross and net):")
    two_ok = True
    for sid, m in COMPONENT.items():
        lo, hi = rng(m); k = call_of(G)[SHOPS4.index(m)]
        sides = "a line each side (%g below, %g above)" % (LINES[0], LINES[1]) if k == 1 else "ONE LINE ONLY"
        vals = [(sid + " lost alone", o["lat"][sid][m]), (sid + " over-corrected alone", o["ov1" if sid == "S1" else "ov2"][m]), ("generous", o["gen"][m]),
                ("cut 1,500", o["cut"]["1500"][m]), ("cut 1,500 net", o["cut"]["1500 net"][m]), ("cut 2,000", o["cut"]["2000"][m]), ("cut 2,000 net", o["cut"]["2000 net"][m])]
        inside = [n for n, v in vals if lo <= v <= hi]
        above = any(v > hi for n, v in vals); below = any(v < lo for n, v in vals)
        good = (k == 1) and not inside and above and below; two_ok &= good
        print("  %s (component of %s): golden %.1f, %s, %s; earned range %.1f to %.1f; %s; nearest miss %.1f points; %s" % (
            m, sid, G[m], names[k], sides, lo, hi, "; ".join("%s %.1f %s" % (n, v, "above" if v > hi else "below" if v < lo else "INSIDE") for n, v in vals),
            min(min(abs(v - lo), abs(v - hi)) for n, v in vals), "TWO-SIDED: all outside, misses on both sides" if good else "TWO-SIDED FAILS"))
    print("\nCut-off family, every setting priced (house rubric, v4 rubric, the components it earns):")
    cmax = [0.0, 0.0]; both = []
    for k, v in o["cut"].items():
        h, v4, lost = price(spec, corelib, v, gcall)
        got = [c for c in COMPONENT.values() if c not in lost]
        cmax = [max(cmax[0], h), max(cmax[1], v4)]
        if len(got) == len(COMPONENT):
            both.append(k)
        print("  %-38s %s  %s  house %2.0f  v4 %2.0f  components earned: %s; asks earned: %s" % (k, " ".join("%5.1f" % v[m] for m in SHOPS4), call_of(v), h, v4, ", ".join(got) or "none", ", ".join(a for a in ASKS if a not in lost) or "none"))
    print("  settings that earn both components: %s; the dearest setting earns %.0f on the house rubric (target 40 or under) and %.0f on v4 (target 50 or under): %s" % (
        both or "none", cmax[0], cmax[1], "CUT-OFF FAMILY HOLDS" if not both and cmax[0] <= 40 and cmax[1] <= 50 else "CUT-OFF FAMILY OVER"))
    li = o["laginfo"]
    print("  lagged fit: %d fitments, coefficient of the serial's lag %.2f and of the position's %.2f (log odds), average marginal effects %.1f and %.1f points; against the new strut: %d new-strut fitments follow an early return at the position and %d follow anything else, jobs read %s" % (
        li["n"], li["bs"], li["bp"], 100 * li["ames"], 100 * li["amep"], o["n_new"][0], o["n_new"][1], o["n_at"]))
    print("\nOne-fact shortcuts (the call, the component, and the jobs each workshop keeps):")
    sc_ok = True
    for sid, key, kk in (("S1", "sc1", "kept1"), ("S2", "sc2", "kept2")):
        m = COMPONENT[sid]; lo, hi = rng(m); v = o[key][m]
        miss_c = not (lo <= v <= hi); miss_call = call_of(o[key]) != gcall; sc_ok &= miss_c and miss_call
        print("  %s: jobs kept %s; files %s (%s); component %s reads %.1f against the earned range %.1f to %.1f (%s)" % (
            sid, o[kk], call_of(o[key]), "wrong call" if miss_call else "THE GOLDEN CALL", m, v, lo, hi, "misses" if miss_c else "LANDS"))
    print("  %s" % ("ONE-FACT SHORTCUTS MISS: each misses the call and its own component" if sc_ok else "ONE-FACT SHORTCUT LANDS"))
    print("\nFalsification check (observed early returns after two in a row of a serial, the second through a reseal, and after two in a row at a position):")
    for k, v in o["fals"].items():
        print("  %-10s observed %d and %d, expected %.0f and %.0f, miss %.0f" % (k, v["o1"], v["o2"], v["e1"], v["e2"], v["miss"]))
    print("\nForward window: the stock at 31 December 2026 against the record's own mean carried to the %d fitted positions: OPEN %.1f against %.1f (of the %.1f, the struts' own chances sum to %.1f and the truck side's to %.1f)" % (
        o["nrun"], G["OPEN"], o["hist"]["OPEN"], G["OPEN"], o["hist"]["STRUT"], o["hist"]["TRUCK"]))
    print()
    return corelib.run(spec)


def sweep(seeds):
    """The whole core, corelib included, on each seed in its own process, four at a time."""
    import subprocess
    from concurrent.futures import ThreadPoolExecutor

    def one(sd):
        r = subprocess.run([sys.executable, os.path.abspath(__file__), "--seed", str(sd)], capture_output=True, text=True)
        L = r.stdout.splitlines()
        last = ([l for l in L if l.startswith("CORE ")] or ["CORE DID NOT FINISH"])[-1]
        fails = [" ".join(l[6:150].split()) for l in L if l.startswith("FAIL")]
        bat = ([l for l in L if "admitted rebuilds off the golden call" in l] or [""])[0]
        flags = [t for t in ("TWO-SIDED FAILS", "CUT-OFF FAMILY OVER", "ONE-FACT SHORTCUT LANDS", "OVER THE TARGET", "OVER THE BAR") if any(t in l for l in L)]
        gl = ([l for l in L if l.startswith("  golden ") and "(" in l[-16:]] or [""])[0]
        two = " | ".join(l.split("nearest miss")[1].split(";")[0].strip() + " (" + l.strip()[0] + ")" for l in L if "(component of S" in l and "nearest miss" in l)
        return sd, last, fails, bat, flags, gl, two
    with ThreadPoolExecutor(4) as ex:
        res = list(ex.map(one, seeds))
    print("Seed sweep (the whole core on each seed): verdict, failing rows, the battery row, the hardening flags, the golden row")
    npass = nbat = 0
    for sd, last, fails, bat, flags, gl, two in res:
        okb = ("call: none" in bat) and bat and float(bat.split("line under an admitted rebuild:")[1].split("per cent")[0]) >= 8.0
        npass += last.startswith("CORE PASS"); nbat += bool(okb)
        print("  %3d  %-28s battery %s (%s)  failing: %s  flags: %s" % (sd, last[:28], "holds" if okb else "OFF", bat.split("call:")[1].strip()[:70] if bat else "no row",
              "; ".join(fails) or "none", "; ".join(flags) or "none"))
        print("       %s; nearest miss on the two-sided rows: %s" % (" ".join(gl.split()), two))
    print("  the whole core passes on %d of %d seeds; the battery row (no admitted rebuild off the call, nearest approach 8 per cent or more) holds on %d of %d" % (npass, len(res), nbat, len(res)))
    return 0


if __name__ == "__main__":
    if "--sweep" in sys.argv:
        sys.exit(sweep(range(11, 19)))
    if "--seed" in sys.argv:
        sys.exit(report(core(int(sys.argv[sys.argv.index("--seed") + 1]), verbose=True)))
    sys.exit(report(core(SEED, verbose=True)))
