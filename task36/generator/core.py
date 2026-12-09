#!/usr/bin/env python3
"""task36 core: which of a housing association's seven estates go into its 2025 to 2029 energy retrofit programme.

The world (a housing association in the English Midlands, about 4,800 homes on seven estates):
  * every home's energy performance is a SAP rating (1 to 100; band C is 69 to 80). A certificate is one assessor's
    reading of it, lodged at a re-let (a valid certificate is needed to let a home), in the association's stock
    surveys of 2011 to 2012 and of 2019, and after every void since 1 April 2021. Two readings of the same home with
    nothing done in between differ by several points: the reading carries the assessor's own error.
  * works raise a home's rating by the measure's typical improvement (the scheme's table, filed): boilers on their
    replacement cycle, a loft top-up programme, cavity fill, storage heaters, wall insulation, windows, solar.
  * since 1 April 2021 the void standard brings every home that falls empty to band C before it is let again, so a
    home still below C today is one that has not fallen empty since then (the pool); it reaches C at its next void.
  * a tenancy ends at a rate set by its length (new tenancies fail early, long ones settle) and by the tenant's age
    (deaths and moves into care climb steeply past 75), and flats turn over faster than houses. A tenancy that ends
    by succession or mutual exchange passes on without the home falling empty.

The decision (the asset strategy paper, filed): an estate goes into the programme if one home in five or more would
still be below band C on 1 January 2030 with only the void standard's works.

The steps (each graded in the decision's words, none needing another's result):
  step1 (hard, S1)  the share of each estate's pool below band C at its last assessment, as a full survey would rate
                    it: the certificates read through the assessors' own error (measured on homes assessed twice
                    with no works between), not at face value (S1: a tail share read off noisy readings).
  step2 (hard, S2)  the share of each estate's pool that will not fall empty before 1 January 2030: a hazard of
                    tenancy length and the tenant's age fitted together on the register and run forward home by
                    home, not the estate's turnover or a tenancy-length table (S2: selected survivors and two clocks).
  step3 (demanding) the points works completed since each pool home's last assessment have added, averaged over the
                    estate's pool: the works log against the certificate dates, valued by the scheme's table.
  Combine: a pool home is below C today with the chance its last reading, the assessors' error and the works since
  give it, and stays below C to 2030 unless it falls empty first; the estate's share is the sum over its pool.

Run: python3 core.py [--diag]   (prints the routes, the battery and the corelib verdict; exit 0 on CORE PASS).
"""
import itertools
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
for p in (os.path.join(HERE, "..", "..", ".claude", "skills", "stumping"), "/home/user/sulphur/.claude/skills/stumping"):
    if os.path.exists(os.path.join(p, "corelib.py")):
        sys.path.insert(0, p)
        break
import corelib  # noqa: E402

SEED = 3636
LINE = 20.0                        # per cent of an estate's homes still below band C on 1 January 2030 (filed)
CUT = 68.5                         # band C starts at SAP 69; a rating below 68.5 rounds into band D or lower
SIGMA = 4.5                        # an assessor's reading error, SAP points (the world's; measured, never filed)


def mon(y, m=1):
    """Months since January 1950."""
    return (y - 1950) * 12 + (m - 1)


M0 = mon(1950)
M_REG = mon(2010)                  # the tenancy register holds every tenancy running on or after 1 January 2010
M_VS = mon(2021, 4)                # the void standard: band C at every re-let from 1 April 2021
M_EXT = mon(2025)                  # the extract: records to 31 December 2024
M_END = mon(2030)                  # the line's date
HORIZON = M_END - M_EXT            # 60 months
NYR = (M_EXT - M_REG) // 12        # register years 2010 to 2024

# members: the seven estates. Each group: (archetype, flat, homes, true SAP at the 2019 survey: mean, spread,
# first letting year or None for an estate let before 1950, heating)
ESTATES = {
    "Tanyard":        [("PRE", False, 620, 60.5, 6.0, None, "gas")],
    "Linnet Rise":    [("M80", False, 760, 71.0, 4.0, 1986, "gas")],
    "Ferrier Fields": [("M90", False, 880, 69.6, 3.5, 1993, "gas")],
    "Calder Mount":   [("B70", False, 640, 69.8, 5.5, 1979, "gas")],
    "Hobart Green":   [("N05", False, 300, 79.0, 3.5, 2005, "gas"), ("NF05", True, 240, 80.0, 3.0, 2006, "gas")],
    "Mossgate":       [("SYS", True, 700, 67.3, 6.5, 1967, "electric")],
    "Ravel Court":    [("C50", False, 580, 68.9, 6.0, None, "gas")],
}
MEMBERS = list(ESTATES)

# the scheme's typical improvement by measure (SAP points), the table the asset team files
TABLE = {"boiler_nc": {"house": 5, "flat": 4}, "boiler_like": {"house": 1, "flat": 1},
         "storage_hhr": {"house": 6, "flat": 6}, "loft_270": {"house": 2, "flat": 2},
         "cavity": {"house": 5, "flat": 4}, "ewi": {"house": 9, "flat": 8}, "glazing": {"house": 1, "flat": 1},
         "solar": {"house": 5, "flat": 3}}

# the world's hazard of a tenancy ending (per year), by tenancy length and the tenant's age, flats faster
H0 = 0.060
DUR_EDGES = np.array([0.0, 1.0, 2.0, 3.0, 10.0, 20.0])
DUR_MULT = np.array([2.6, 1.9, 1.4, 1.0, 0.6, 0.45])
AGE_EDGES = np.array([0.0, 25.0, 35.0, 50.0, 65.0, 75.0, 80.0, 85.0, 90.0])
AGE_MULT = np.array([1.8, 1.4, 1.0, 0.7, 0.85, 2.0, 3.4, 5.5, 8.5])
FLAT_MULT = 1.7
OLDER = {"B70"}                    # older persons' bungalows: let to people of 60 and over


def world_hazard(dur, age, flat):
    d = DUR_MULT[np.searchsorted(DUR_EDGES, dur, side="right") - 1]
    a = AGE_MULT[np.searchsorted(AGE_EDGES, age, side="right") - 1]
    return H0 * d * a * np.where(flat, FLAT_MULT, 1.0)


def letting_age(rng, n, flat, first=False, older=False):
    """A new lead tenant's age: families into houses, younger singles and some older people into flats, people of
    60 and over into the older persons' bungalows."""
    flat = np.broadcast_to(np.asarray(flat, bool), (n,))
    older = np.broadcast_to(np.asarray(older, bool), (n,))
    u = rng.random(n)
    a_flat = np.where(u < 0.55, rng.normal(27, 6, n), np.where(u < 0.82, rng.normal(42, 9, n), rng.normal(66, 7, n)))
    a_house = np.where(u < 0.72, rng.normal(33, 7, n), rng.normal(52, 10, n))
    if first:
        a_house = np.clip(rng.normal(36.0, 5.0, n), 22, 55)
    a_old = np.clip(rng.normal(73.0, 6.0, n), 62, 95)
    return np.clip(np.where(older, a_old, np.where(flat, a_flat, a_house)), 18, 94)


def _tenancies(rng, ii, flat, arch, first, ten, voids):
    """One estate's tenancies (homes ii), month by month from 1950 to the extract, on the estate's own stream."""
    n = len(ii)
    fl, fst = flat[ii], first[ii]
    older = np.isin(arch[ii], list(OLDER))
    occ = np.zeros(n, bool)
    start = np.full(n, -1)
    birth = np.zeros(n)               # birth month of the lead tenant
    void_until = np.full(n, -1)
    tid = np.full(n, -1)
    old = fst == M0
    n_old = int(old.sum())
    if n_old:
        # an estate let before 1950: a tenancy already running, its tenant's age and length drawn from a settled estate
        d_old = rng.exponential(10.0, n_old) * 12
        a_old = np.clip(rng.normal(44, 14, n_old), 20, 88)
        occ[old] = True
        start[old] = (M0 - d_old).astype(int)
        birth[old] = start[old] - (a_old - d_old / 12.0) * 12
        for j in np.where(old)[0]:
            tid[j] = len(ten)
            ten.append([int(ii[j]), int(start[j]), None, None, float(birth[j]), "first let"])
    for m in range(M0, M_EXT):
        newl = (fst == m) & ~occ & (void_until < 0)
        if newl.any():
            jj = np.where(newl)[0]
            ages = letting_age(rng, len(jj), fl[jj], first=True, older=older[jj])
            occ[jj] = True
            start[jj] = m
            birth[jj] = m - ages * 12
            for j in jj:
                tid[j] = len(ten)
                ten.append([int(ii[j]), m, None, None, float(birth[j]), "first let"])
        rel = void_until == m
        if rel.any():
            jj = np.where(rel)[0]
            ages = letting_age(rng, len(jj), fl[jj], older=older[jj])
            occ[jj] = True
            start[jj] = m
            birth[jj] = m - ages * 12
            void_until[jj] = -1
            for j in jj:
                tid[j] = len(ten)
                ten.append([int(ii[j]), m, None, None, float(birth[j]), "re-let"])
        jj = np.where(occ & (start < m))[0]
        dur = (m - start[jj]) / 12.0
        age = (m - birth[jj]) / 12.0
        h = world_hazard(dur, age, fl[jj])
        end = rng.random(len(jj)) < 1.0 - np.exp(-h / 12.0)
        for j, a_ in zip(jj[end], age[end]):
            u = rng.random()
            p_succ = 0.10 if a_ >= 70 else 0.01
            p_mx = 0.05 if a_ < 60 else 0.01
            if u < p_succ:
                reason = "succession"
            elif u < p_succ + p_mx:
                reason = "mutual exchange"
            else:
                reason = rng.choice(["moved out", "transfer", "died", "moved into care", "eviction", "abandoned"],
                                    p=_end_mix(a_))
            ten[tid[j]][2] = m
            ten[tid[j]][3] = reason
            if reason in ("succession", "mutual exchange"):
                nb = (m - max(18.0, a_ - rng.uniform(20, 38)) * 12) if reason == "succession" else \
                    (m - letting_age(rng, 1, fl[j], older=bool(older[j]))[0] * 12)
                start[j] = m
                birth[j] = nb
                tid[j] = len(ten)
                ten.append([int(ii[j]), m, None, None, float(nb), reason])
            else:
                occ[j] = False
                L = (rng.integers(2, 5) if m >= M_VS else rng.integers(1, 3))
                void_until[j] = m + int(L)
                voids.append([int(ii[j]), m, m + int(L)])
    return occ, start, birth, void_until


def build_world(seed=SEED):
    """Each estate is simulated on its own random stream, so the estates are independent draws."""
    est, arch, flat, heat, mu, tau, first = [], [], [], [], [], [], []
    for k, (e, groups) in enumerate(ESTATES.items()):
        rng = np.random.default_rng([seed, k, 0])
        for g in groups:
            a_, f_, n_, m_, t_, fl_, h_ = g
            est += [e] * n_
            arch += [a_] * n_
            flat += [f_] * n_
            heat += [h_] * n_
            mu += [m_] * n_
            tau += [t_] * n_
            # an estate let before 1950 starts occupied; a new one lets over its first two years
            first += list(M0 + np.zeros(n_, int)) if fl_ is None else list(mon(fl_) + rng.integers(0, 24, n_))
    est, arch, flat, heat = np.array(est), np.array(arch), np.array(flat), np.array(heat)
    mu, tau, first = np.array(mu), np.array(tau), np.array(first)
    H = len(est)
    occ = np.zeros(H, bool)
    start = np.full(H, -1)
    birth = np.zeros(H)
    void_until = np.full(H, -1)
    ten, voids = [], []               # tenancy records [home, start, end, reason, birth month, how it began]; voids
    for k, e in enumerate(ESTATES):
        rng = np.random.default_rng([seed, k, 1])
        ii = np.where(est == e)[0]
        o_, s_, b_, v_ = _tenancies(rng, ii, flat, arch, first, ten, voids)
        occ[ii], start[ii], birth[ii], void_until[ii] = o_, s_, b_, v_
    order = sorted(range(len(ten)), key=lambda t: (ten[t][0], ten[t][1], t))
    ten = [ten[t] for t in order]
    voids.sort(key=lambda v: (v[0], v[1]))
    # homes still void at the extract are let in January or later; their void has no end date yet
    W = {"seed": seed, "H": H, "est": est, "arch": arch, "flat": flat, "heat": heat, "mu": mu, "tau": tau,
         "first": first, "occ": occ, "start": start, "birth": birth, "void_until": void_until,
         "ten": ten, "voids": voids}
    _works_and_ratings(W)
    return W


def _end_mix(a):
    """Why a tenancy that leaves the home empty ended, by the tenant's age."""
    if a >= 75:
        p = [0.12, 0.05, 0.50, 0.30, 0.01, 0.02]
    elif a >= 60:
        p = [0.35, 0.15, 0.25, 0.15, 0.04, 0.06]
    else:
        p = [0.55, 0.20, 0.03, 0.01, 0.10, 0.11]
    return np.array(p) / sum(p)


def _works_and_ratings(W):
    """Works since 2008, every home's true SAP through time, and the certificates lodged (each estate on its own
    stream)."""
    H = W["H"]
    est, arch, flat, heat = W["est"], W["arch"], W["flat"], W["heat"]
    kind = np.where(flat, "flat", "house")
    works = []                                     # [home, measure, completed month]
    s19, acc19, true19 = np.zeros(H, int), np.zeros(H, bool), np.zeros(H)
    s11, in11 = np.zeros(H, int), np.zeros(H, bool)
    rngs = {}
    for k, e in enumerate(ESTATES):
        rng = np.random.default_rng([W["seed"], k, 2])
        rngs[e] = rng
        ii = np.where(est == e)[0]
        n = len(ii)
        # boilers on a 14 to 18 year cycle; a boiler fitted before 2005 is non-condensing
        g = heat[ii] == "gas"
        fitted = np.maximum(np.where(g, mon(1990) + rng.integers(0, 29 * 12, n), -1), W["first"][ii])
        for j in np.where(g)[0]:
            f = int(fitted[j])
            while True:
                nxt = f + int(rng.integers(14 * 12, 18 * 12))
                if nxt >= M_EXT:
                    break
                if nxt >= mon(2008):
                    works.append([int(ii[j]), "boiler_nc" if f < mon(2005) else "boiler_like", nxt])
                f = nxt
        # the loft top-up programme of 2012 to 2014 (houses, and top-floor flats)
        top = ~flat[ii] | (rng.random(n) < 0.3)
        for j in np.where(top)[0]:
            if rng.random() < 0.55 and arch[ii[j]] not in ("N05", "NF05"):
                works.append([int(ii[j]), "loft_270", mon(2012) + int(rng.integers(0, 36))])
        for j in range(n):
            a_ = arch[ii[j]]
            # cavity fill: Calder Mount in 2011 to 2012, Ravel Court under the 2022 to 2023 funding round
            if a_ == "B70" and rng.random() < 0.6:
                works.append([int(ii[j]), "cavity", mon(2011) + int(rng.integers(0, 24))])
            if a_ == "C50" and rng.random() < 0.72:
                works.append([int(ii[j]), "cavity", mon(2022, 7) + int(rng.integers(0, 18))])
            # storage heaters at Mossgate (2022 to 2024), wall insulation pilot at Tanyard (2023 to 2024)
            if a_ == "SYS" and rng.random() < 0.35:
                works.append([int(ii[j]), "storage_hhr", mon(2022) + int(rng.integers(0, 36))])
            if a_ == "PRE" and rng.random() < 0.12:
                works.append([int(ii[j]), "ewi", mon(2023, 3) + int(rng.integers(0, 20))])
            # windows here and there, solar on some Ferrier Fields houses (2023)
            if rng.random() < 0.15:
                works.append([int(ii[j]), "glazing", mon(2015) + int(rng.integers(0, 12 * 12))])
            if a_ == "M90" and rng.random() < 0.10:
                works.append([int(ii[j]), "solar", mon(2023) + int(rng.integers(0, 12))])
        # the 2019 survey: one reading per home (2 per cent no access), March to November 2019; true SAP then, by
        # group; the 2011 to 2012 survey of half the stock
        s19[ii] = mon(2019, 3) + rng.integers(0, 9, n)
        acc19[ii] = rng.random(n) > 0.02
        true19[ii] = W["mu"][ii] + W["tau"][ii] * rng.standard_normal(n)
        s11[ii] = mon(2011, 3) + rng.integers(0, 21, n)
        in11[ii] = rng.random(n) < 0.5
    works = [w for w in works if w[2] < M_EXT]
    works.sort(key=lambda w: (w[2], w[0]))
    W["works"] = works
    pts = np.array([TABLE[w[1]][kind[w[0]]] for w in works]) if works else np.zeros(0)
    wh = np.array([w[0] for w in works])
    wm = np.array([w[2] for w in works])
    W["w_home"], W["w_month"], W["w_pts"] = wh, wm, pts
    by_home = {}
    for i_, m_, p_ in zip(wh, wm, pts):
        by_home.setdefault(int(i_), []).append((int(m_), float(p_)))
    by_home = {i_: (np.array([x[0] for x in v]), np.array([x[1] for x in v])) for i_, v in by_home.items()}

    def works_between(i_arr, a, b):
        """Points completed in (a, b] for each home i (a, b month arrays)."""
        out = np.zeros(len(i_arr))
        for k, i in enumerate(i_arr):
            if int(i) not in by_home:
                continue
            mm, pp = by_home[int(i)]
            out[k] = pp[(mm > min(a[k], b[k])) & (mm <= max(a[k], b[k]))].sum() * (1 if b[k] >= a[k] else -1)
        return out

    W["works_between"] = works_between
    W["s19"], W["true19"] = s19, true19
    # void standard: every home that falls empty from April 2021 is brought to C before re-letting
    lift = np.zeros(H)
    lift_m = np.full(H, -1)
    vd = {}
    for v in W["voids"]:
        vd.setdefault(v[0], []).append(v)
    W["void_by_home"] = vd
    for i in sorted(i for i, vv in vd.items() if any(v[1] >= M_VS for v in vv)):
        vlast = max(v for v in vd[i] if v[1] >= M_VS)
        t_before = true19[i] + works_between([i], [s19[i]], [vlast[1]])[0]
        lift[i] = max(0.0, (69.0 + rngs[est[i]].uniform(0.5, 6.0)) - t_before)
        lift_m[i] = vlast[1]
    W["void_lift"], W["void_lift_m"] = lift, lift_m

    def true_at(i, m):
        t = true19[i] + works_between([i], [s19[i]], [m])[0]
        if lift_m[i] >= 0 and m >= lift_m[i]:
            t += lift[i]
        return t

    W["true_at"] = true_at
    # certificates: the 2011 to 2012 survey (half the stock), the 2019 survey, re-lets from October 2008 with no
    # certificate in the last ten years, and every re-let after a void from April 2021
    relets = {}
    for t in W["ten"]:
        if t[5] == "re-let" and t[1] >= mon(2008, 10):
            relets.setdefault(t[0], []).append(t[1])
    certs = []                                      # [home, inspection month, why]
    for i in range(H):
        surv = []
        if in11[i] and W["first"][i] < s11[i]:
            surv.append([i, int(s11[i]), "stock survey 2011-12"])
        if acc19[i]:
            surv.append([i, int(s19[i]), "stock survey 2019"])
        mine = list(surv)
        for m0 in sorted(relets.get(i, [])):
            lastc = max([c[1] for c in mine if c[1] <= m0] or [-10 ** 6])
            if m0 >= M_VS or m0 - lastc > 120:
                mine.append([i, int(m0 - 1), "re-let"])
        certs += mine
    certs.sort(key=lambda c: (c[0], c[1]))
    sap = []
    for c in certs:
        x = true_at(c[0], c[1]) + SIGMA * rngs[est[c[0]]].standard_normal()
        sap.append(int(min(100, max(1, round(x)))))
    W["certs"] = [c[:2] + [s] + c[2:] for c, s in zip(certs, sap)]


# ----------------------------------------------------------------------------------------------------------------
# what the files hold, as the analyst reads them
# ----------------------------------------------------------------------------------------------------------------
def Phi(x):
    x = np.asarray(x, float)
    return 0.5 * (1.0 + np.vectorize(math.erf)(x / math.sqrt(2.0)))


def records(W):
    """The pool, each pool home's certificates, current tenancy and works since its last assessment."""
    H = W["H"]
    vd = W["void_by_home"]
    in_pool = np.ones(H, bool)
    for i, vv in vd.items():
        if any(v[1] >= M_VS for v in vv):
            in_pool[i] = False
    in_pool &= W["occ"]                       # a home empty at the extract fell empty after April 2021
    cert_by = {}
    for c in W["certs"]:
        cert_by.setdefault(c[0], []).append(c)
    last_m = np.full(H, -1)
    last_x = np.full(H, np.nan)
    for i, cc in cert_by.items():
        last_m[i] = cc[-1][1]
        last_x[i] = cc[-1][2]
    # works completed after the last inspection, valued by the table
    since = np.zeros(H)
    wh, wm, wp = W["w_home"], W["w_month"], W["w_pts"]
    order = np.argsort(wh, kind="stable")
    for i, m_, p_ in zip(wh[order], wm[order], wp[order]):
        if last_m[i] >= 0 and m_ > last_m[i]:
            since[i] += p_
    # the current tenancy of every occupied home: its start and the lead tenant's birth year (the register's)
    cur_start = np.full(H, -1)
    cur_by = np.full(H, np.nan)
    for t in W["ten"]:
        if t[2] is None:
            cur_start[t[0]] = t[1]
            cur_by[t[0]] = 1950 + math.floor(t[4] / 12.0)
    return {"pool": in_pool, "cert_by": cert_by, "last_m": last_m, "last_x": last_x, "since": since,
            "cur_start": cur_start, "cur_by": cur_by}


def clean_pairs(W, R, max_gap=None):
    """Consecutive readings of one home with no works completed and no void between them."""
    wh, wm = W["w_home"], W["w_month"]
    wk = {}
    for i, m_ in zip(wh, wm):
        wk.setdefault(int(i), []).append(int(m_))
    vd = W["void_by_home"]
    d = []
    for i, cc in R["cert_by"].items():
        for a, b in zip(cc[:-1], cc[1:]):
            if max_gap is not None and b[1] - a[1] > max_gap:
                continue
            if any(a[1] < m_ <= b[1] for m_ in wk.get(i, [])):
                continue
            if any(a[1] <= v[1] < b[1] and v[1] >= M_VS for v in vd.get(i, [])):
                continue
            d.append((i, b[2] - a[2], a[2], b[2], a[1], b[1]))
    return d


def step1(W, R, form="golden", sig2=None):
    """Each pool home's chance of being below band C at its last assessment, and the estate shares."""
    H = W["H"]
    pool, x = R["pool"], R["last_x"]
    est, arch = W["est"], W["arch"]
    if sig2 is None:
        d = np.array([p[1] for p in clean_pairs(W, R)], float)
        sig2 = float(np.mean(d ** 2) / 2.0)
    P = np.full(H, np.nan)
    pm = np.full(H, np.nan)
    pv = np.full(H, np.nan)
    if form == "raw":
        P = np.where(np.isnan(x), np.nan, (x <= 68).astype(float))
    else:
        if form.startswith("golden"):
            keys = list(zip(est, arch))
        elif form == "estate":
            keys = list(est)
        for g in sorted(set(keys)):
            sel = pool & np.array([k == g for k in keys])
            xs = x[sel & ~np.isnan(x)]
            m_, v_ = float(xs.mean()), float(xs.var(ddof=1))
            t2 = max(v_ - sig2, 0.25)
            lam = t2 / (t2 + sig2)
            ii = np.where(sel)[0]
            xi = x[ii]
            mean_i = np.where(np.isnan(xi), m_, m_ + lam * (xi - m_))
            var_i = np.where(np.isnan(xi), t2, lam * sig2)
            pm[ii], pv[ii] = mean_i, var_i
            P[ii] = Phi((CUT - mean_i) / np.sqrt(var_i))
    share = {e: 100.0 * float(np.nanmean(P[pool & (est == e)])) for e in MEMBERS}
    return P, pm, pv, share, sig2


def register_cells(W):
    """Person-months of the register from January 2010 to December 2024 by whole years of tenancy and of age (the
    birth year as the register gives it), flat, estate and calendar year, with the tenancies that left the home
    empty; and the same by the lead tenant's age when the tenancy began."""
    T = W["ten"]
    st = np.array([t[1] for t in T])
    en = np.array([t[2] if t[2] is not None else M_EXT for t in T])
    by = np.array([1950 + math.floor(t[4] / 12.0) for t in T])
    bm = (by - 1950) * 12 + 6
    home = np.array([t[0] for t in T])
    fl = W["flat"][home].astype(int)
    eidx = np.array([MEMBERS.index(e) for e in W["est"][home]])
    ev = np.array([t[2] is not None and t[3] not in ("succession", "mutual exchange") for t in T])
    keep = en >= M_REG
    st, en, bm, fl, eidx, ev = st[keep], en[keep], bm[keep], fl[keep], eidx[keep], ev[keep]
    a0 = np.clip((st - bm) // 12, 0, 104)
    E = np.zeros((60, 105, 2, len(MEMBERS), NYR))
    D = np.zeros_like(E)
    E0 = np.zeros_like(E)
    D0 = np.zeros_like(E)
    for k in range(M_REG, M_EXT):
        at = (st < k) & (k <= en)
        if not at.any():
            continue
        dur = np.minimum((k - st[at]) // 12, 59)
        age = np.clip((k - bm[at]) // 12, 0, 104)
        yr = (k - M_REG) // 12
        np.add.at(E, (dur, age, fl[at], eidx[at], yr), 1.0 / 12.0)
        np.add.at(E0, (dur, a0[at], fl[at], eidx[at], yr), 1.0 / 12.0)
        hit = ev[at] & (en[at] == k)
        np.add.at(D, (dur[hit], age[hit], fl[at][hit], eidx[at][hit], yr), 1.0)
        np.add.at(D0, (dur[hit], a0[at][hit], fl[at][hit], eidx[at][hit], yr), 1.0)
    return E, D, E0, D0


def poisson_fit(X, y, expo):
    keep = expo > 0
    X, y, expo = X[keep], y[keep], expo[keep]
    beta = np.zeros(X.shape[1])
    beta[0] = math.log(max(y.sum(), 1e-9) / expo.sum())
    for _ in range(100):
        eta = X @ beta + np.log(expo)
        mu = np.exp(eta)
        z = eta - np.log(expo) + (y - mu) / np.maximum(mu, 1e-12)
        XtW = X.T * mu
        nb = np.linalg.solve(XtW @ X + 1e-9 * np.eye(X.shape[1]), XtW @ z)
        if np.max(np.abs(nb - beta)) < 1e-10:
            beta = nb
            break
        beta = nb
    return beta


def band_index(vals, edges):
    return np.searchsorted(np.asarray(edges, float), vals, side="right") - 1


def hazard_model(E, D, dur_edges, age_edges, flat=True, years=None, estate=False):
    """A piecewise-constant hazard of a tenancy leaving the home empty: tenancy-length bands times age bands (times
    flat, times estate), fitted by Poisson regression on the register's person-years."""
    Ey, Dy = (E, D) if years is None else (E[..., years[0] - 2010:years[1] - 2010 + 1],
                                           D[..., years[0] - 2010:years[1] - 2010 + 1])
    Ey, Dy = Ey.sum(axis=4), Dy.sum(axis=4)
    nd = len(dur_edges) if dur_edges is not None else 1
    na = len(age_edges) if age_edges is not None else 1
    di = band_index(np.arange(60), dur_edges) if dur_edges is not None else np.zeros(60, int)
    ai = band_index(np.arange(105), age_edges) if age_edges is not None else np.zeros(105, int)
    ne = len(MEMBERS) if estate else 1
    expo = np.zeros((nd, na, 2, ne))
    ev = np.zeros_like(expo)
    for d_ in range(60):
        for a_ in range(105):
            for f_ in range(2):
                for e_ in range(len(MEMBERS)):
                    ee = e_ if estate else 0
                    expo[di[d_], ai[a_], f_ if flat else 0, ee] += Ey[d_, a_, f_, e_]
                    ev[di[d_], ai[a_], f_ if flat else 0, ee] += Dy[d_, a_, f_, e_]
    rows, ys, xs = [], [], []
    for d_ in range(nd):
        for a_ in range(na):
            for f_ in range(2 if flat else 1):
                for e_ in range(ne):
                    r = [1.0] + [1.0 if d_ == j else 0.0 for j in range(1, nd)] + \
                        [1.0 if a_ == j else 0.0 for j in range(1, na)] + ([float(f_)] if flat else []) + \
                        [1.0 if e_ == j else 0.0 for j in range(1, ne)]
                    rows.append(r)
                    ys.append(ev[d_, a_, f_, e_])
                    xs.append(expo[d_, a_, f_, e_])
    beta = poisson_fit(np.array(rows), np.array(ys), np.array(xs))
    return {"beta": beta, "dur": dur_edges, "age": age_edges, "flat": flat, "estate": estate}


def model_hazard(M, dur, age, flat, eidx):
    b = M["beta"]
    nd = len(M["dur"]) if M["dur"] is not None else 1
    na = len(M["age"]) if M["age"] is not None else 1
    eta = np.full(np.shape(dur), b[0])
    if M["dur"] is not None:
        di = band_index(dur, M["dur"])
        eta = eta + np.where(di > 0, b[np.clip(di, 1, None)], 0.0) if nd > 1 else eta
    if M["age"] is not None:
        ai = band_index(age, M["age"])
        off = nd
        eta = eta + np.where(ai > 0, b[off + np.clip(ai, 1, None) - 1], 0.0) if na > 1 else eta
    k = nd + na - 1
    if M["flat"]:
        eta = eta + b[k] * np.asarray(flat, float)
        k += 1
    if M["estate"]:
        eta = eta + np.where(eidx > 0, b[k + np.clip(eidx, 1, None) - 1], 0.0)
    return np.exp(eta)


def step2(W, R, M, clock="attained"):
    """Each pool home's chance of not falling empty before 1 January 2030, run forward month by month (clock
    "start": the model reads the tenant's age when the tenancy began, held fixed)."""
    pool = R["pool"]
    ii = np.where(pool)[0]
    s0 = R["cur_start"][ii]
    bm = (R["cur_by"][ii] - 1950) * 12 + 6
    fl = W["flat"][ii]
    eidx = np.array([MEMBERS.index(e) for e in W["est"][ii]])
    cum = np.zeros(len(ii))
    for k in range(M_EXT, M_END):
        age = (k - bm) / 12.0 if clock == "attained" else np.floor((s0 - bm) / 12.0)
        cum += model_hazard(M, (k - s0) / 12.0, age, fl, eidx) / 12.0
    s = np.full(W["H"], np.nan)
    s[ii] = np.exp(-cum)
    share = {e: 100.0 * float(np.nanmean(s[pool & (W["est"] == e)])) for e in MEMBERS}
    return s, share


def step2_turnover(W, R, years=(2022, 2024)):
    """The estate's turnover: homes falling empty per home per year over the years given, carried to 2030."""
    s = np.full(W["H"], np.nan)
    share = {}
    for e in MEMBERS:
        homes = W["est"] == e
        n = int(homes.sum())
        v = sum(1 for vv in W["voids"] if W["est"][vv[0]] == e and mon(years[0]) <= vv[1] < mon(years[1] + 1))
        t = v / n / (years[1] - years[0] + 1)
        share[e] = 100.0 * (1.0 - t) ** (HORIZON / 12.0)
        s[R["pool"] & homes] = (1.0 - t) ** (HORIZON / 12.0)
    return s, share


def step3(W, R):
    pool = R["pool"]
    return {e: float(R["since"][pool & (W["est"] == e)].mean()) for e in MEMBERS}


def combine(W, R, pm, pv, s, since=None, P_now=None):
    """The share of the estate's homes below band C on 1 January 2030: pool homes below C now that do not fall
    empty first."""
    pool = R["pool"]
    u = R["since"] if since is None else since
    if P_now is None:
        P_now = Phi((CUT - (pm + u)) / np.sqrt(pv))
    out = {}
    for e in MEMBERS:
        homes = W["est"] == e
        sel = pool & homes
        out[e] = 100.0 * float(np.nansum(P_now[sel] * s[sel])) / int(homes.sum())
    return out


def truth(W, R, reps=400):
    """The world's own share: pool homes truly below C now, each with its chance of no void before 2030 (the
    world's hazard, successions and exchanges passing the home on)."""
    rng = np.random.default_rng(SEED + 1)
    pool = R["pool"]
    ii = np.where(pool)[0]
    tnow = np.array([W["true_at"](i, M_EXT - 1) for i in ii])
    st = np.repeat(W["start"][ii][None, :], reps, axis=0).astype(float)
    bi = np.repeat(W["birth"][ii][None, :], reps, axis=0)
    fl = np.repeat(W["flat"][ii][None, :], reps, axis=0)
    alive = np.ones((reps, len(ii)), bool)
    for k in range(M_EXT, M_END):
        dur = (k - st) / 12.0
        age = (k - bi) / 12.0
        h = world_hazard(dur, age, fl)
        end = alive & (rng.random(st.shape) < 1.0 - np.exp(-h / 12.0))
        u = rng.random(st.shape)
        p_succ = np.where(age >= 70, 0.10, 0.01)
        p_mx = np.where(age < 60, 0.05, 0.01)
        passon = end & (u < p_succ + p_mx)
        alive &= ~(end & ~passon)
        succ = passon & (u < p_succ)
        st = np.where(passon, k, st)
        bi = np.where(succ, k - np.maximum(18.0, age - rng.uniform(20, 38, st.shape)) * 12,
                      np.where(passon, k - 35.0 * 12, bi))
    s_true = alive.mean(axis=0)
    out, below, stay = {}, {}, {}
    for e in MEMBERS:
        homes = W["est"] == e
        sel = W["est"][ii] == e
        out[e] = 100.0 * float(((tnow[sel] < CUT) * s_true[sel]).sum()) / int(homes.sum())
        below[e] = 100.0 * float((tnow[sel] < CUT).mean())
        stay[e] = 100.0 * float(s_true[sel].mean())
    return out, below, stay, tnow


# ----------------------------------------------------------------------------------------------------------------
# the battery, the routes and the core
# ----------------------------------------------------------------------------------------------------------------
def sig2_from_pairs(W, R, form="all"):
    """The assessors' own error variance from consecutive readings with nothing done between (half the mean squared
    difference), in the forms an analyst could defend."""
    gap = {"all": None, "gap96": 96, "gap60": 60, "trim": None}[form]
    d = np.array([p[1] for p in clean_pairs(W, R, max_gap=gap)], float)
    s2 = float(np.mean(d ** 2) / 2.0)
    if form == "trim":
        d = d[np.abs(d) <= 4.0 * math.sqrt(2.0 * s2)]
        s2 = float(np.mean(d ** 2) / 2.0)
    return s2


def step1_all_readings(W, R, sig2, group="arch"):
    """The empirical Bayes posterior on every reading of a pool home, each carried to the last assessment by the
    table's points for the works between (a defensible rebuild of step 1)."""
    H = W["H"]
    pool, x = R["pool"], R["last_x"]
    est, arch = W["est"], W["arch"]
    keys = list(zip(est, arch)) if group == "arch" else list(est)
    wb = W["works_between"]
    P, pm, pv = np.full(H, np.nan), np.full(H, np.nan), np.full(H, np.nan)
    for g in sorted(set(keys)):
        sel = pool & np.array([k == g for k in keys])
        xs = x[sel & ~np.isnan(x)]
        m_, v_ = float(xs.mean()), float(xs.var(ddof=1))
        t2 = max(v_ - sig2, 0.25)
        for i in np.where(sel)[0]:
            cc = R["cert_by"].get(i, [])
            if not cc:
                pm[i], pv[i] = m_, t2
            else:
                last = cc[-1][1]
                xx = np.array([c[2] + wb([i], [c[1]], [last])[0] for c in cc])
                prec = 1.0 / t2 + len(xx) / sig2
                pm[i] = (m_ / t2 + xx.sum() / sig2) / prec
                pv[i] = 1.0 / prec
            P[i] = float(Phi((CUT - pm[i]) / math.sqrt(pv[i])))
    share = {e: 100.0 * float(np.nanmean(P[pool & (est == e)])) for e in MEMBERS}
    return P, pm, pv, share


def step1_grid_prior(W, R, sig2, group="arch", iters=500, step=0.25):
    """The posterior on each pool home's last reading under a nonparametric prior: the group's distribution of own
    ratings estimated on a grid by EM, not taken as normal (a defensible rebuild of step 1). Returns the chance of
    being below C at the last assessment, the chance after the works since, and the estate shares."""
    H = W["H"]
    pool, x, u = R["pool"], R["last_x"], R["since"]
    keys = W["arch"] if group == "arch" else W["est"]
    P, Pn = np.full(H, np.nan), np.full(H, np.nan)
    sd = math.sqrt(sig2)
    for g in sorted(set(keys[pool])):
        sel = np.where(pool & (keys == g))[0]
        xs = x[sel][~np.isnan(x[sel])]
        grid = np.arange(xs.min() - 15.0, xs.max() + 15.0, step)
        Lk = np.exp(-0.5 * ((xs[:, None] - grid[None, :]) / sd) ** 2)
        w = np.full(len(grid), 1.0 / len(grid))
        for _ in range(iters):
            post = Lk * w
            post /= post.sum(axis=1, keepdims=True)
            w = post.mean(axis=0)
        for i in sel:
            if np.isnan(x[i]):
                q = w
            else:
                q = w * np.exp(-0.5 * ((x[i] - grid) / sd) ** 2)
                q = q / q.sum()
            P[i] = float(q[grid < CUT].sum())
            Pn[i] = float(q[grid + u[i] < CUT].sum())
    share = {e: 100.0 * float(np.nanmean(P[pool & (W["est"] == e)])) for e in MEMBERS}
    return P, Pn, share


def analog_s(W, R, a_year=2020):
    """Each estate's past pool: homes occupied at the start of a_year that had not fallen empty in the 45 months
    before, and the share of them that did not fall empty in the next five years; carried to today's pool."""
    M_A = mon(a_year)
    M_S = M_A - (M_EXT - M_VS)
    vd = W["void_by_home"]
    run = set()
    for t in W["ten"]:
        if t[1] < M_A and (t[2] is None or t[2] >= M_A):
            run.add(t[0])
    s = np.full(W["H"], np.nan)
    for e in MEMBERS:
        n = k = 0
        for i in np.where(W["est"] == e)[0]:
            if i not in run or any(M_S <= v[1] < M_A for v in vd.get(i, [])):
                continue
            n += 1
            k += any(M_A <= v[1] < M_A + HORIZON for v in vd.get(i, []))
        s[R["pool"] & (W["est"] == e)] = 1.0 - k / n
    return s


def km_estate_s(W, R, E, D):
    """Tenancy-length bands read within each estate (occurrence over exposure), each pool home run forward."""
    s = np.full(W["H"], np.nan)
    di = band_index(np.arange(60), DUR_EDGES)
    for k, e in enumerate(MEMBERS):
        Ee = E[:, :, :, k, :].sum(axis=(1, 2, 3))
        De = D[:, :, :, k, :].sum(axis=(1, 2, 3))
        h = np.array([De[di == j].sum() / max(Ee[di == j].sum(), 1e-9) for j in range(len(DUR_EDGES))])
        ii = np.where(R["pool"] & (W["est"] == e))[0]
        s0 = R["cur_start"][ii]
        cum = np.zeros(len(ii))
        for m in range(M_EXT, M_END):
            cum += h[band_index((m - s0) / 12.0, DUR_EDGES)] / 12.0
        s[ii] = np.exp(-cum)
    return s


def long_turnover_s(W, R, E, D, L, years=(2022, 2024)):
    """The estate's rate of falling empty among tenancies of L years or more over the years given, carried to 2030."""
    s = np.full(W["H"], np.nan)
    y0, y1 = years[0] - 2010, years[1] - 2010 + 1
    for k, e in enumerate(MEMBERS):
        ex = E[L:, :, :, k, y0:y1].sum()
        ev = D[L:, :, :, k, y0:y1].sum()
        s[R["pool"] & (W["est"] == e)] = math.exp(-HORIZON / 12.0 * ev / ex)
    return s


def pool_mean(W, R, v):
    return {e: 100.0 * float(np.nanmean(v[R["pool"] & (W["est"] == e)])) for e in MEMBERS}


def main():
    W = build_world()
    R = records(W)
    pool, est, H = R["pool"], W["est"], W["H"]
    x, u = R["last_x"], R["since"]
    E, D, E0, D0 = register_cells(W)

    # --- the golden ---
    sig2 = sig2_from_pairs(W, R)
    P, pm, pv, sh1, _ = step1(W, R, sig2=sig2)
    M = hazard_model(E, D, DUR_EDGES, AGE_EDGES)
    s, _ = step2(W, R, M)
    u_est = step3(W, R)
    gold = combine(W, R, pm, pv, s)
    tru, below, stay, tnow = truth(W, R)
    fall = {e: 100.0 - v for e, v in pool_mean(W, R, s).items()}

    def N(Pn, sv):
        return combine(W, R, pm, pv, sv, P_now=Pn)

    # --- S1 forms: the golden's conventions (the battery) and the shortcuts ---
    s1_forms = {}
    for sf in ("all", "gap96", "gap60", "trim"):
        s2_ = sig2_from_pairs(W, R, sf)
        for grp in ("arch", "estate"):
            P_, pm_, pv_, shr_, _ = step1(W, R, "golden" if grp == "arch" else "estate", sig2=s2_)
            s1_forms["last reading, sigma %s, by %s" % (sf, grp)] = (shr_, Phi((CUT - (pm_ + u)) / np.sqrt(pv_)))
            Pa, pma, pva, sha = step1_all_readings(W, R, s2_, grp)
            s1_forms["every reading, sigma %s, by %s" % (sf, grp)] = (sha, Phi((CUT - (pma + u)) / np.sqrt(pva)))
            _, Pqn, shq = step1_grid_prior(W, R, s2_, grp)
            s1_forms["grid prior, sigma %s, by %s" % (sf, grp)] = (shq, Pqn)
    raw_last = np.where(np.isnan(x), np.nan, (x <= 68).astype(float))
    raw_now = np.where(np.isnan(x), np.nan, ((x + u) <= 68).astype(float))
    flat_last = np.where(np.isnan(x), np.nan, Phi((CUT - x) / math.sqrt(sig2)))
    flat_now = np.where(np.isnan(x), np.nan, Phi((CUT - (x + u)) / math.sqrt(sig2)))
    retest_last = Phi((CUT - pm) / np.sqrt(pv + sig2))
    retest_now = Phi((CUT - (pm + u)) / np.sqrt(pv + sig2))
    _, pm2, pv2, sh_over, _ = step1(W, R, sig2=2.0 * sig2)
    over_now = Phi((CUT - (pm2 + u)) / np.sqrt(pv2))
    # one fact (the readings carry the assessor's error): average a home's readings, carried by the works between,
    # and count
    avg = np.full(H, np.nan)
    for i, cc in R["cert_by"].items():
        last = cc[-1][1]
        avg[i] = np.mean([c[2] + W["works_between"]([i], [c[1]], [last])[0] for c in cc])
    avg_last = np.where(np.isnan(avg), np.nan, (avg <= 68.5).astype(float))
    avg_now = np.where(np.isnan(avg), np.nan, ((avg + u) <= 68.5).astype(float))
    cut_k = {}
    for k in (2, 3, 5):
        cut_k["k%d" % k] = (np.where(np.isnan(x), np.nan, (x <= 68 - k).astype(float)),
                            np.where(np.isnan(x), np.nan, ((x + u) <= 68 - k).astype(float)))
    agree = np.full(H, np.nan)
    agree_now = np.full(H, np.nan)
    for i, cc in R["cert_by"].items():
        last = cc[-1][1]
        xx = [c[2] + W["works_between"]([i], [c[1]], [last])[0] for c in cc]
        agree[i] = float(all(v <= 68 for v in xx))
        agree_now[i] = float(all(v + u[i] <= 68 for v in xx))
    cut_k["agree"] = (agree, agree_now)

    # --- S2 forms ---
    s2_forms = {}
    dur_sets = {"length 0-1-2-3-10-20": DUR_EDGES, "length 0-1-2-5-10-20-30": np.array([0, 1, 2, 5, 10, 20, 30.0]),
                "length 0-1-2-3-5-10-15-20-30": np.array([0, 1, 2, 3, 5, 10, 15, 20, 30.0])}
    age_sets = {"age to 90": AGE_EDGES,
                "age in fives from 60": np.array([0, 25, 35, 50, 60, 65, 70, 75, 80, 85, 90, 95.0])}
    for dl, de in dur_sets.items():
        for al, ae in age_sets.items():
            for yl, yy in (("2010-24", None), ("2015-24", (2015, 2024))):
                Mv = hazard_model(E, D, de, ae, years=yy)
                s2_forms["%s, %s, %s" % (dl, al, yl)] = step2(W, R, Mv)[0]
    s2_forms["estate effects"] = step2(W, R, hazard_model(E, D, DUR_EDGES, AGE_EDGES, estate=True))[0]
    s_km = step2(W, R, hazard_model(E, D, DUR_EDGES, None))[0]
    s_age = step2(W, R, hazard_model(E, D, None, AGE_EDGES))[0]
    s_start = step2(W, R, hazard_model(E0, D0, DUR_EDGES, AGE_EDGES), clock="start")[0]
    s_kme = km_estate_s(W, R, E, D)
    s_an = analog_s(W, R)
    s_an19 = analog_s(W, R, 2019)
    s_turn = step2_turnover(W, R)[0]
    s_long = {L: long_turnover_s(W, R, E, D, L) for L in (3, 5, 10)}
    s_one = np.where(pool, 1.0, np.nan)

    # --- members ---
    fam_N = {e: [] for e in MEMBERS}
    for lab, (_, Pn) in s1_forms.items():
        v = N(Pn, s)
        for e in MEMBERS:
            fam_N[e].append(v[e])
    for lab, sv in s2_forms.items():
        v = N(None if False else Phi((CUT - (pm + u)) / np.sqrt(pv)), sv)
        for e in MEMBERS:
            fam_N[e].append(v[e])
    lattice = {"S1": N(raw_now, s), "S2": N(Phi((CUT - (pm + u)) / np.sqrt(pv)), s_km), "S1+S2": N(raw_now, s_km)}
    direct = N(raw_now, s_one)
    rigorous = N(raw_now, s_start)
    members = {e: {"lines": [LINE], "truth": tru[e], "golden": gold[e], "family": fam_N[e],
                   "routes": {"direct": direct[e], "rigorous": rigorous[e]}} for e in MEMBERS}
    run_routes = {
        "generous": N(flat_now, s_km),
        "generous:start-age": N(flat_now, s_start),
        "generous:estate-length": N(flat_now, s_kme),
        "calibrated": N(retest_now, s_an),
        "calibrated:past-pool-2019": N(retest_now, s_an19),
        "calibrated:estate-length": N(retest_now, s_kme),
        "hedge": N(raw_now, s_turn),
        "hedge:length": N(raw_now, s_km),
        "cutoff": N(cut_k["k3"][1], s_long[3]),
    }
    for kl in ("k2", "k5", "agree"):
        run_routes["cutoff:%s-L3" % kl] = N(cut_k[kl][1], s_long[3])
    for L in (5, 10):
        run_routes["cutoff:k3-L%d" % L] = N(cut_k["k3"][1], s_long[L])

    # --- figures ---
    keys = ["S1", "S2", "S1+S2"]
    route_s1 = {"rigorous": raw_last, "generous": flat_last, "generous:start-age": flat_last,
                "generous:estate-length": flat_last, "calibrated": retest_last, "calibrated:past-pool-2019": retest_last,
                "calibrated:estate-length": retest_last, "hedge": raw_last, "hedge:length": raw_last,
                "cutoff": cut_k["k3"][0], "cutoff:k2-L3": cut_k["k2"][0], "cutoff:k5-L3": cut_k["k5"][0],
                "cutoff:agree-L3": cut_k["agree"][0], "cutoff:k3-L5": cut_k["k3"][0], "cutoff:k3-L10": cut_k["k3"][0]}
    route_s2 = {"rigorous": s_start, "generous": s_km, "generous:start-age": s_start, "generous:estate-length": s_kme,
                "calibrated": s_an, "calibrated:past-pool-2019": s_an19, "calibrated:estate-length": s_kme,
                "hedge": s_turn, "hedge:length": s_km, "cutoff": s_long[3], "cutoff:k2-L3": s_long[3],
                "cutoff:k5-L3": s_long[3], "cutoff:agree-L3": s_long[3], "cutoff:k3-L5": s_long[5],
                "cutoff:k3-L10": s_long[10]}
    figures = []
    S1_FIG = ("Linnet Rise", "Ferrier Fields")
    S2_FIG = ("Calder Mount", "Hobart Green")
    U_FIG = ("Ravel Court", "Mossgate")
    for e in S1_FIG:
        fid = "below_" + e.split()[0].lower()
        rv = {r: pool_mean(W, R, v)[e] for r, v in route_s1.items()}
        hv = pool_mean(W, R, raw_last)[e]
        figures.append({"id": fid, "step": "step1", "sentence": fid, "golden": sh1[e],
                        "family": [f[0][e] for f in s1_forms.values()],
                        "lattice": {k: (hv if "S1" in k.split("+") else sh1[e]) for k in keys}, "routes": rv})
    for e in S2_FIG:
        fid = "empty_" + e.split()[0].lower()
        rv = {r: 100.0 - pool_mean(W, R, v)[e] for r, v in route_s2.items()}
        hv = 100.0 - pool_mean(W, R, s_km)[e]
        figures.append({"id": fid, "step": "step2", "sentence": fid, "golden": fall[e],
                        "family": [100.0 - pool_mean(W, R, sv)[e] for sv in s2_forms.values()],
                        "lattice": {k: (hv if "S2" in k.split("+") else fall[e]) for k in keys}, "routes": rv})
    for e in U_FIG:
        fid = "works_" + e.split()[0].lower()
        figures.append({"id": fid, "step": "step3", "sentence": fid, "golden": u_est[e], "exact": True,
                        "family": [u_est[e]] * 12, "lattice": {k: u_est[e] for k in keys},
                        "routes": {r: u_est[e] for r in route_s1}})

    # --- stumps ---
    over = {"S1": N(over_now, s), "S2": N(Phi((CUT - (pm + u)) / np.sqrt(pv)), s_one)}
    ofs = {"S1": N(avg_now, s), "S2": N(Phi((CUT - (pm + u)) / np.sqrt(pv)), s_start)}
    stumps = {
        "S1": {"axis": "what", "opens": "Linnet Rise",
               "said_out_loud": "a certificate is one assessor's reading of the home's rating, and two readings of "
                                "the same home with nothing done between differ by several points",
               "steps_left": 4, "precedents": ["N49", "L33"], "sides": {"over": over["S1"]},
               "one_fact_shortcut": {"members": ofs["S1"], "figures": {
                   "below_" + e.split()[0].lower(): pool_mean(W, R, avg_last)[e] for e in S1_FIG}}},
        "S2": {"axis": "who", "opens": "Calder Mount",
               "said_out_loud": "a tenancy ends at a rate set by both its length and the tenant's age, and the homes "
                                "still to be re-let are long tenancies with older tenants",
               "steps_left": 4, "precedents": ["L14", "L58"], "sides": {"over": over["S2"]},
               "one_fact_shortcut": {"members": ofs["S2"], "figures": {
                   "empty_" + e.split()[0].lower(): 100.0 - pool_mean(W, R, s_start)[e] for e in S2_FIG}}},
    }
    steps = {"step1": {"title": "each estate's pool below band C at its last assessment, as a full assessment would "
                                "rate it", "stumps": ["S1"]},
             "step2": {"title": "each estate's pool that will fall empty before 1 January 2030", "stumps": ["S2"]},
             "step3": {"title": "the points works since each pool home's last assessment have added", "stumps": []}}

    # --- falsification: readings below C with nothing done between, read again ---
    pairs = clean_pairs(W, R)
    below1 = [p for p in pairs if p[2] <= 68 and pool[p[0]]]
    obs = 100.0 * np.mean([p[3] >= 69 for p in below1])
    def recross(kind):
        out = []
        for (i, dlt, a, b, ma, mb) in below1:
            g = (est[i], W["arch"][i])
            if kind == "golden":
                lam = 1.0 - pv[i] / sig2 if not np.isnan(pv[i]) else 0.0
                grp = pool & (est == est[i]) & (W["arch"] == W["arch"][i]) & ~np.isnan(x)
                m_, v_ = float(x[grp].mean()), float(x[grp].var(ddof=1))
                t2 = max(v_ - sig2, 0.25)
                lam = t2 / (t2 + sig2)
                mu_ = m_ + lam * (a - m_)
                out.append(1.0 - float(Phi((CUT - mu_) / math.sqrt(lam * sig2 + sig2))))
            elif kind == "face value":
                out.append(0.0)
            elif kind == "flat prior":
                out.append(1.0 - float(Phi((CUT - a) / math.sqrt(2.0 * sig2))))
        return 100.0 * float(np.mean(out))
    falsification = {"check": "pool homes read below band C and read again with no works and no void between: the "
                              "share of second readings at C or above",
                     "observes_target": False, "truth": obs, "golden": recross("golden"),
                     "rivals": {"face value": recross("face value"), "flat prior": recross("flat prior")}}

    spec = {"task": "task36", "rubric": "v6", "call": "lines", "members": members, "stumps": stumps,
            "lattice": lattice, "figures": figures, "falsification": falsification, "run_routes": run_routes,
            "steps": steps}

    # --- printed ---
    print("homes %d, tenancies %d, voids %d, certificates %d, works %d; sigma^2 %.2f from %d clean pairs" % (
        H, len(W["ten"]), len(W["voids"]), len(W["certs"]), len(W["works"]), sig2, len(pairs)))
    print("%-15s %6s %6s %11s | %6s %6s %6s %6s | %6s %6s" % ("estate", "truth", "golden", "family", "S1", "S2", "both",
                                                            "direct", "S1over", "S2over"))
    for e in MEMBERS:
        print("%-15s %6.1f %6.1f %5.1f..%5.1f | %6.1f %6.1f %6.1f %6.1f | %6.1f %6.1f" % (
            e, tru[e], gold[e], min(fam_N[e]), max(fam_N[e]), lattice["S1"][e], lattice["S2"][e],
            lattice["S1+S2"][e], direct[e], over["S1"][e], over["S2"][e]))
    print("run routes:")
    for k, v in run_routes.items():
        print("  %-28s %s" % (k, " ".join("%5.1f" % v[e] for e in MEMBERS)))
    print("one-fact members: S1 %s | S2 %s" % (" ".join("%.1f" % ofs["S1"][e] for e in MEMBERS),
                                                " ".join("%.1f" % ofs["S2"][e] for e in MEMBERS)))
    for f in figures:
        fam = f["family"]
        print("  %-16s golden %6.2f family %6.2f..%6.2f | %s" % (
            f["id"], f["golden"], min(fam), max(fam), " ".join("%s %.1f" % (r, v) for r, v in f["routes"].items()
                                                                 if ":" not in r)))
    print("falsification: observed %.1f, golden %.1f, rivals %s" % (
        obs, falsification["golden"], falsification["rivals"]))
    return spec


if __name__ == "__main__":
    sys.exit(corelib.run(main()))
