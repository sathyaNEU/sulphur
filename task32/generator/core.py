#!/usr/bin/env python3
"""task32/generator/core.py: the best core of the coordinator's decision C, the Carrow Vale further-offending
comparison. It does NOT stand: it ends on CORE FAIL with one failing check (the second stump is a catch, landed by
keeping the releases whose name key nobody else carries), and task32 is not drawn (DESIGN_NOTE.md, Tried and rejected).

Arithmetic on this world's own arrays: no prompt is read and nothing is solved. The script simulates the process
that makes the probation service's records (who is released, who offends again, whether the offence ends in a court
conviction or a police out-of-court disposal, how a release with no record number is matched to the court register
on a name key and how often two people share one, and what the supervising officer ticks at each quarterly review),
then computes each watch-list unit's further-offending rate on the either-route footing under the golden
estimators, the lattice of lost stumps, the variant battery, the direct, rigorous and run routes, the coded
one-fact shortcuts and the falsification check, and hands the spec to stumping/corelib.py.

    python3 task32/generator/core.py                   # the core table and CORE PASS level N
    CORE_DETAIL=1 python3 task32/generator/core.py     # the same, after the figures the design note quotes
    CORE_SEEDS=8 python3 task32/generator/core.py      # the golden's error against the truth on other seeds

Kept for the first stump (the review model, em_fit) and for the measured routes; no build reads it.
"""
import os
import sys

os.environ.setdefault("VECLIB_MAXIMUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")

import numpy as np  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", ".claude", "skills", "stumping"))

SEED = 320905
# ----------------------------------------------------------------------------------------------------------------
# 1. The service: twelve delivery units in two divisions; six of them are on the board's watch list
# ----------------------------------------------------------------------------------------------------------------
UNITS = ["N1", "N2", "N3", "N4", "N5", "N6", "S1", "S2", "S3", "S4", "S5", "S6"]
U = len(UNITS)
IDX = {u: i for i, u in enumerate(UNITS)}
DIV = np.array([0] * 6 + [1] * 6)                           # 0 North, 1 South
MEMBERS = {"G": "N2", "W": "S4", "Q": "S1", "V": "S2", "P": "N4", "K": "N6"}      # the watch list
N_REL = np.array([5200, 6100, 4300, 5600, 3900, 4800, 5400, 6000, 4500, 6600, 4100, 5000]) * 2   # released April 2022 to March 2024
BAR = 42.0                                                  # the board's bar, per cent of releases (filed)
THETA = np.array([.415, .450, .415, .350, .410, .355, .390, .392, .395, .381, .395, .395])  # offend again in 12 months
KAPPA = np.array([.24, .28, .22, .26, .21, .25, .14, .16, .13, .17, .12, .15])    # of those, dealt with out of court only
ALSO = 0.15                                                 # convicted and also given an out-of-court disposal
ONSET = np.array([.38, .27, .20, .15])                      # the quarter after release in which the disposal falls
A_FY = np.array([.012, .013, .014, .015, .012, .012, .050, .026, .027, .010, .030, .025])   # a tick with no disposal behind it
B_FN = np.array([.28, .36, .26, .30, .24, .28, .15, .18, .16, .20, .13, .16])     # a disposal the review does not record
REV_A = np.array([1.05, 1.00, 0.98, 0.97])                  # the first review's ticks are a little looser
REV_B = np.array([0.97, 1.00, 1.00, 1.03])
S_NAME = np.array([.24, .25, .22, .26, .21, .23, .18, .34, .36, .52, .37, .35])   # releases with no record number
ZIPF = np.array([.92, .95, .90, .96, .93, .94, 1.10, 1.05, 1.08, 1.22, 1.07, 1.05])   # how few surnames a district has
COURT = np.array([10500, 12800, 9000, 11500, 8200, 9800, 11000, 12400, 9300, 13800, 8500, 10200]) * 2.5  # court persons a year
DELTA = 0.30                                                # releases with no record number offend again less
IDX_MULT = 4                                                # the person index holds about five times the cohort's names
YEARS = np.arange(1960, 2000)
DEC = (YEARS - 1960) // 10
N_SUR, N_INI = 1500, 22
PAT = np.array([[(p >> (3 - j)) & 1 for j in range(4)] for p in range(16)])       # the sixteen review patterns
ZK = np.array([[1 if j + 1 >= k else 0 for j in range(4)] for k in (1, 2, 3, 4, 5)])   # true status by onset class


def _pmf(x):
    x = np.asarray(x, dtype=float)
    return x / x.sum()


def _draw(rng, pmf_rows, which):
    """One draw per row of `which` from the pmf that row names (vectorised inverse cdf)."""
    cdf = np.cumsum(pmf_rows, axis=1)
    return np.minimum((rng.random(len(which))[:, None] > cdf[which]).sum(1), pmf_rows.shape[1] - 1)


def world(seed=SEED):
    rng = np.random.default_rng(seed)
    w = {}
    base = rng.permutation(N_SUR)                           # a division shares most of its common surnames
    f_sur = np.zeros((U, N_SUR))
    for u in range(U):
        order = base.copy() if DIV[u] == 0 else np.roll(base, 400)
        k = np.sort(rng.choice(N_SUR, 500, replace=False))  # and every district has names of its own
        order[k] = order[rng.permutation(k)]
        f_sur[u, order] = _pmf(np.arange(1, N_SUR + 1.0) ** -ZIPF[u])
    g_ini = np.stack([_pmf(rng.gamma(2.2, 1.0, N_INI)) for _ in range(4)])       # first initials by birth decade
    age_id = _pmf(np.exp((YEARS - 1960) / 16.0))            # releases with a record number are younger
    age_nm = _pmf(np.exp(-(YEARS - 1960) / 40.0))           # legacy records are older
    age_ct = _pmf(np.exp((YEARS - 1960) / 13.0))            # the court register's convicted persons
    age_ix = _pmf(0.6 * age_id + 0.4 * age_nm)              # everyone the service has supervised
    court = np.round(COURT[:, None] * age_ct[None, :] * rng.lognormal(0.0, 0.05, (U, len(YEARS))))   # filed table
    agefac = 0.72 + 0.56 * (YEARS - 1960) / 39.0
    names = ("unit", "name", "yi", "sur", "ini", "offend", "conv", "ooc", "chance", "lam")
    cols = {k: [] for k in names}
    revs, ix = [], {k: [] for k in ("unit", "yi", "sur", "ini")}
    for u in range(U):
        n = int(N_REL[u])
        name = rng.random(n) < S_NAME[u]
        yi = np.where(name, rng.choice(len(YEARS), n, p=age_nm), rng.choice(len(YEARS), n, p=age_id))
        sur = rng.choice(N_SUR, n, p=f_sur[u])
        ini = _draw(rng, g_ini, DEC[yi])
        p = agefac[yi] * np.where(name, 1.0 - DELTA, 1.0)
        p = np.clip(THETA[u] * p / p.mean(), 0.0, 0.95)
        offend = rng.random(n) < p
        only = offend & (rng.random(n) < KAPPA[u])          # dealt with by the police, never taken to court
        conv = offend & ~only
        ooc = only | (conv & (rng.random(n) < ALSO))
        onset = rng.choice(4, n, p=ONSET) + 1
        z = ooc[:, None] & (np.arange(1, 5)[None, :] >= onset[:, None])          # the status the review asks for
        y = np.where(z, rng.random((n, 4)) > B_FN[u] * REV_B[None, :], rng.random((n, 4)) < A_FY[u] * REV_A[None, :])
        lam = np.zeros(n)
        for d in np.nonzero(DIV == DIV[u])[0]:              # the match is run inside the division
            lam += court[d, yi] / 12.0 * f_sur[d, sur] * g_ini[DEC[yi], ini]
        chance = name & (rng.random(n) < 1.0 - np.exp(-lam))
        for k, v in zip(names, (np.full(n, u), name, yi, sur, ini, offend, conv, ooc, chance, lam)):
            cols[k].append(v)
        revs.append(y.astype(int))
        m = IDX_MULT * n                                    # the rest of the person index for this district
        iy = rng.choice(len(YEARS), m, p=age_ix)
        for k, v in zip(("unit", "yi", "sur", "ini"), (np.full(m, u), iy, rng.choice(N_SUR, m, p=f_sur[u]), _draw(rng, g_ini, DEC[iy]))):
            ix[k].append(v)
    w.update({k: np.concatenate(v) for k, v in cols.items()})
    w["rev"] = np.concatenate(revs)
    w["pat"] = w["rev"] @ np.array([8, 4, 2, 1])
    w["matched"] = w["conv"] | w["chance"]                  # what the register link returns
    w["grp"] = np.where(w["name"], np.where(w["matched"], 2, 3), np.where(w["matched"], 0, 1))
    for k in ix:                                            # the index also holds the cohort itself
        w["ix_" + k] = np.concatenate(ix[k] + [w[k]])
    w.update(court=court, f_sur=f_sur, g_ini=g_ini)
    return w


# ----------------------------------------------------------------------------------------------------------------
# 2. The estimators. They read only what the files will hold: the release register (unit, record number or name
#    key, birth year, the register link's result), the review forms (four per release, one tick each), the person
#    index (unit, name key, birth year) and the court register's persons by district and birth year. No file holds
#    offend, conv, ooc, chance or lam.
# ----------------------------------------------------------------------------------------------------------------
def chance_rate(w, mode="joint", band="decade", loo=True, form="exp"):
    """Each release's chance of sharing its name key with someone in the court register (0 where a number exists)."""
    unit, yi, sur, ini, name = w["unit"], w["yi"], w["sur"], w["ini"], w["name"]
    lam, lbin = np.zeros(len(unit)), np.zeros(len(unit))
    bw = {"decade": 10, "five": 5, "all": 40}[band]
    nb = 40 // bw
    bnd = (YEARS[yi] - 1960) // bw
    xb = (YEARS[w["ix_yi"]] - 1960) // bw
    for d in range(U):
        a = w["ix_unit"] == d
        b = DIV[unit] == DIV[d]
        own = (unit[b] == d) & loo                          # a release is not its own namesake
        tot = np.bincount(xb[a], minlength=nb).astype(float)
        if mode == "joint":                                 # namesakes counted on the whole key, district by district
            cnt = np.bincount((xb[a] * N_SUR + w["ix_sur"][a]) * N_INI + w["ix_ini"][a], minlength=nb * N_SUR * N_INI)
            f = (cnt[(bnd[b] * N_SUR + sur[b]) * N_INI + ini[b]] - own) / np.maximum(tot[bnd[b]] - own, 1.0)
        else:                                               # the surname's share times the initial's share in the band
            fs = np.bincount(w["ix_sur"][a], minlength=N_SUR) / a.sum()
            fi = np.bincount(xb[a] * N_INI + w["ix_ini"][a], minlength=nb * N_INI) / np.maximum(tot, 1.0).repeat(N_INI)
            f = fs[sur[b]] * fi[bnd[b] * N_INI + ini[b]]
        lam[b] += w["court"][d, yi[b]] / 12.0 * f
        lbin[b] += w["court"][d, yi[b]] / 12.0 * np.log1p(-np.minimum(f, 0.5))
    out = 1.0 - np.exp(-lam) if form == "exp" else 1.0 - np.exp(lbin)       # Poisson, or one draw per court person
    return np.where(name, out, 0.0)


def own_convictions(w, link="joint", strata="decade", how="cell", **kw):
    """Name-key releases with a conviction of their own, by unit."""
    unit, name, mt = w["unit"], w["name"], w["matched"].astype(float)
    n_nm = np.bincount(unit[name], minlength=U).astype(float)
    m_nm = np.bincount(unit[name], mt[name], U)
    n_id = np.bincount(unit[~name], minlength=U).astype(float)
    m_id = np.bincount(unit[~name], mt[~name], U)
    if link == "face":                                      # the link's result read as it stands
        return m_nm.copy()
    if link == "idonly":                                    # the numbered releases' rate carried to the rest
        return n_nm * m_id / n_id
    dec = DEC[w["yi"]]
    if link == "typegap":                                   # name-key against numbered releases, by unit and decade
        own = m_nm.copy()
        for u in range(U):
            for d in range(4):
                b = (unit == u) & (dec == d)
                nm, idl = b & name, b & ~name
                if nm.sum() and idl.sum():
                    own[u] -= max(mt[nm].mean() - mt[idl].mean(), 0.0) * nm.sum()
        return own
    if link == "unique":                                    # only keys nobody else in the division's index carries
        key = (w["ix_yi"] * N_SUR + w["ix_sur"]) * N_INI + w["ix_ini"]
        own = np.zeros(U)
        for dv in (0, 1):
            cnt = np.bincount(key[DIV[w["ix_unit"]] == dv], minlength=40 * N_SUR * N_INI)
            b = name & (DIV[unit] == dv)
            alone = cnt[(w["yi"][b] * N_SUR + w["sur"][b]) * N_INI + w["ini"][b]] <= 1
            for u in np.nonzero(DIV == dv)[0]:
                k = alone & (unit[b] == u)
                own[u] = mt[b][k].mean() * n_nm[u]
        return own
    phi = chance_rate(w, link, band=kw.get("band", "decade"), loo=kw.get("loo", True), form=kw.get("form", "exp"))
    own = np.zeros(U)
    if how == "each":                                       # release by release
        v = np.clip((mt - phi) / (1.0 - phi), -5.0, 1.0)
        return np.clip(np.bincount(unit[name], v[name], U), 0.0, n_nm)
    st = dec if strata == "decade" else np.zeros(len(unit), dtype=int)
    for u in range(U):
        for s_ in np.unique(st[(unit == u) & name]):
            b = (unit == u) & name & (st == s_)
            own[u] += np.clip((mt[b].mean() - phi[b].mean()) / max(1.0 - phi[b].mean(), 1e-9), 0.0, 1.0) * b.sum()
    return own


def _lik(a, b):
    """P(pattern | onset class): 16 x 5, with a and b one value each or one per review."""
    a, b = np.broadcast_to(a, 4), np.broadcast_to(b, 4)
    py = np.where(ZK[None, :, :] == 1, np.where(PAT[:, None, :] == 1, 1 - b, b), np.where(PAT[:, None, :] == 1, a, 1 - a))
    return py.prod(2)


def em_fit(cnt, hazard="free", fix_a=None, fix_b=None, a_by="one", share=None, iters=4000, tol=1e-10):
    """The review model for one unit: the true status never goes back, each review misreports it with a chance
    of a tick too many (a) or a tick too few (b). cnt is groups x 16; returns a, b, the onset shares by group and
    the chi-square of the fitted pattern counts."""
    G = cnt.shape[0]
    pi = np.tile(np.array([.05, .04, .03, .03, .85]), (G, 1))
    a = np.full(4, 0.02 if fix_a is None else fix_a)
    b = np.full(4, 0.20 if fix_b is None else fix_b)
    use = np.ones(G, dtype=bool) if share is None else share
    nz, zz = (1 - ZK)[None, :, :], ZK[None, :, :]
    for _ in range(iters):
        L = _lik(a, b)
        post = pi[:, None, :] * L[None, :, :]
        post = post / np.maximum(post.sum(2, keepdims=True), 1e-300)
        ex = cnt[:, :, None] * post                         # expected releases by group, pattern and onset class
        new = ex.sum(1) / np.maximum(cnt.sum(1, keepdims=True), 1e-9)
        if hazard == "geom":                                # one chance of a first disposal per quarter
            nk = ex.sum(1)
            h = nk[:, :4].sum(1) / np.maximum((nk[:, :4] * np.arange(1, 5)).sum(1) + 4 * nk[:, 4], 1e-9)
            new = np.column_stack([h * (1 - h) ** k for k in range(4)] + [(1 - h) ** 4])
        tot = ex[use].sum(0)                                # 16 x 5
        fy = (tot[:, :, None] * nz * PAT[:, None, :]).sum((0, 1))
        sn = (tot[:, :, None] * nz).sum((0, 1))
        fn = (tot[:, :, None] * zz * (1 - PAT[:, None, :])).sum((0, 1))
        sy = (tot[:, :, None] * zz).sum((0, 1))
        na = fy / np.maximum(sn, 1e-9) if a_by == "review" else np.full(4, fy.sum() / max(sn.sum(), 1e-9))
        nb_ = np.full(4, fn.sum() / max(sy.sum(), 1e-9))
        na = a if fix_a is not None else na
        nb_ = b if fix_b is not None else nb_
        done = max(np.abs(new - pi).max(), np.abs(na - a).max(), np.abs(nb_ - b).max()) < tol
        pi, a, b = new, na, nb_
        if done:
            break
    fit = cnt.sum(1, keepdims=True) * (pi @ _lik(a, b).T)
    chi = float(((cnt - fit) ** 2 / np.maximum(fit, 0.5)).sum())
    return a, b, pi, chi


def review_shares(w, rev="fit", hazard="free", ab="unit", a_by="one", fit_on="all", **kw):
    """The share of each unit's releases, group by group, with an out-of-court disposal in the twelve months.
    Groups: 0 numbered and convicted, 1 numbered and not, 2 name-key and matched, 3 name-key and not matched."""
    cnt = np.zeros((U, 4, 16))
    np.add.at(cnt, (w["unit"], w["grp"], w["pat"]), 1.0)
    q, chi, ab_out = np.zeros((U, 4)), np.zeros(U), np.zeros((U, 2))
    if rev != "fit":
        rule = {"ever": PAT.sum(1) >= 1, "last": PAT[:, 3] == 1, "two": PAT.sum(1) >= 2,
                "conf": (PAT.sum(1) >= 2) | (PAT[:, 3] == 1),
                "strict": np.array([p.sum() >= 1 and all(p[j] <= p[j + 1] for j in range(3)) for p in PAT])}[rev]
        q = (cnt * rule[None, None, :]).sum(2) / np.maximum(cnt.sum(2), 1.0)
        fa, fb = (0.0, None) if rev == "ever" else (None, 0.0)      # what the rule takes the ticks to be
        for u in range(U):
            chi[u] = em_fit(cnt[u], fix_a=fa, fix_b=fb, iters=600)[3]
        return q, chi, ab_out
    for u in range(U):
        if ab == "type":                                    # numbered and name-key releases fitted apart
            for g in (np.array([0, 1]), np.array([2, 3])):
                a, b, pi, c = em_fit(cnt[u][g], hazard=hazard, a_by=a_by)
                q[u, g] = 1.0 - pi[:, 4]
                chi[u] += c
            ab_out[u] = (a.mean(), b.mean())
            continue
        share = np.array([False, True, False, True]) if fit_on == "nonconv" else None
        a, b, pi, chi[u] = em_fit(cnt[u], hazard=hazard, a_by=a_by, share=share)
        q[u] = 1.0 - pi[:, 4]
        ab_out[u] = (a.mean(), b.mean())
    return q, chi, ab_out


def estimate(w, rev="fit", link="joint", **kw):
    """Every unit's further-offending rate on the either-route footing (per cent of its releases), on one route."""
    unit, grp = w["unit"], w["grp"]
    ng = np.zeros((U, 4))
    np.add.at(ng, (unit, grp), 1.0)
    n_nm = ng[:, 2] + ng[:, 3]
    own = own_convictions(w, link, strata=kw.get("strata", "decade"), how=kw.get("how", "cell"), band=kw.get("band", "decade"),
                          loo=kw.get("loo", True), form=kw.get("form", "exp"))
    q, chi, ab = review_shares(w, rev, hazard=kw.get("hazard", "free"), ab=kw.get("ab", "unit"), a_by=kw.get("a_by", "one"),
                               fit_on=kw.get("fit_on", "all"))
    q_nm = q[:, 1] if link == "idonly" else q[:, 3]         # the not-convicted name-key releases' own share
    num = ng[:, 0] + own + ng[:, 1] * q[:, 1] + (n_nm - own) * q_nm
    return {"rate": 100 * num / N_REL, "ooc": (ng * q).sum(1), "own": ng[:, 0] + own, "chance": ng[:, 2] - own,
            "chi": chi, "ab": ab, "q": q, "model": link in ("joint", "product")}


def truth(w):
    by = lambda v: np.bincount(w["unit"], v.astype(float), U)
    return {"rate": 100 * by(w["offend"]) / N_REL, "ooc": by(w["ooc"]), "own": by(w["conv"]),
            "chance": by(w["chance"] & ~w["conv"])}


def gradient(w, e):
    """Inside each unit and birth decade, the matched rate of the name-key releases whose key is commoner than the
    cell's median less the rate of the rest, against what the route's reading predicts: a fitted chance predicts
    (1 - own rate) x the difference in chance, a rule that takes no account of the key predicts none (squared
    error over its sampling variance, averaged over the cells; numbered releases have no key)."""
    phi = chance_rate(w)
    unit, dec, nm, mt = w["unit"], DEC[w["yi"]], w["name"], w["matched"].astype(float)
    out = []
    for u in range(U):
        for d in range(4):
            b = nm & (unit == u) & (dec == d)
            if b.sum() < 80:
                continue
            hi = phi[b] > np.median(phi[b])
            m, x = mt[b], phi[b]
            if hi.sum() < 20 or (~hi).sum() < 20:
                continue
            obs = m[hi].mean() - m[~hi].mean()
            var = max(m.mean() * (1 - m.mean()), 1e-6) * (1.0 / hi.sum() + 1.0 / (~hi).sum())
            t = np.clip((m.mean() - x.mean()) / max(1 - x.mean(), 1e-9), 0.0, 1.0)
            pred = (1 - t) * (x[hi].mean() - x[~hi].mean()) if e["model"] else 0.0
            out.append((obs - pred) ** 2 / var)
    return float(np.mean(out))


def dispersion(w, e):
    """Two sets of counts a route's own reading has to reproduce (near one for a model that does): the sixteen
    review patterns unit by unit, and the matched rate across fifths of name commonness."""
    a = float(e["chi"].sum() / (U * (4 * 15 - 4 * 4 - 2)))
    b = gradient(w, e)
    return (a + b) / 2.0, a, b


# ----------------------------------------------------------------------------------------------------------------
# 3. The routes. Each stump's lost route is the likeliest recorded run route for that judgment, with every reflex
#    of precedents.json granted to the careful pass (the union of the two routes person by person, the counting
#    rules, the case-mix work): S1 lost is a tick at any review counted as a disposal (L54), S2 lost is the
#    register link accepted as returned (L56, L53).
# ----------------------------------------------------------------------------------------------------------------
GOLD = dict(rev="fit", link="joint")
LOST = {"S1": dict(rev="ever"), "S2": dict(link="face")}
# The coded one-fact shortcuts are the obvious one-step fixes once each mechanism is named: for S1 the tick at the
# last review (the status as it stands), for S2 the releases whose name key nobody else in the index carries (a
# filter). The second one lands the call and the component, which is why this core does not stand (see the note).
SHORTCUT = {"S1": dict(rev="last"), "S2": dict(link="unique")}
OVER = {"S1": dict(rev="two"), "S2": dict(link="idonly")}
ROUTES = {
    "direct": dict(rev="ever", link="face"),
    "rigorous": dict(rev="conf", link="typegap"),
    "generous": dict(rev="strict", link="idonly"),
    "hedge": dict(rev="ever", link="face"),
    "cutoff": dict(rev="two", link="unique"),
}
EXTRA = {"S1 last review": dict(rev="last"), "S1 two ticks": dict(rev="two"), "S1 confirmed": dict(rev="conf"),
         "S1 unbroken": dict(rev="strict"), "S2 numbered only": dict(link="idonly"), "S2 type gap": dict(link="typegap"),
         "S2 unique keys": dict(link="unique")}                 # "S1 confirmed" (two ticks, or one at the last review) lands the call
VARIANTS = [dict(hazard="geom"), dict(a_by="review"), dict(fit_on="nonconv"), dict(ab="type"),
            dict(link="product"), dict(band="five"), dict(loo=False), dict(form="binom"), dict(strata="all"), dict(how="each"),
            dict(hazard="geom", link="product"), dict(a_by="review", band="five"), dict(fit_on="nonconv", how="each"),
            dict(ab="type", strata="all"), dict(link="product", band="five", form="binom"), dict(hazard="geom", loo=False)]
SIDS = ["S1", "S2"]
COMP = {"S1": "C1_out_of_court_disposals", "S2": "C2_own_convictions"}


def run(w, opts):
    return estimate(w, **{**GOLD, **opts})


def members_of(e):
    return {m: round(float(e["rate"][IDX[u]]), 3) for m, u in MEMBERS.items()}


def figs_of(e):
    div = lambda d: float((e["rate"] * N_REL)[DIV == d].sum() / N_REL[DIV == d].sum())
    return {"C1_out_of_court_disposals": round(float(e["ooc"].sum()), 1), "C2_own_convictions": round(float(e["own"].sum()), 1),
            "rate_North": round(div(0), 3), "rate_South": round(div(1), 3)}


def build_spec(w):
    t, g = truth(w), run(w, {})
    fam = [run(w, v) for v in VARIANTS]
    lat = {"S1": run(w, LOST["S1"]), "S2": run(w, LOST["S2"]), "S1+S2": run(w, {**LOST["S1"], **LOST["S2"]})}
    over = {s: run(w, OVER[s]) for s in SIDS}
    short = {s: run(w, SHORTCUT[s]) for s in SIDS}
    routes = {k: run(w, v) for k, v in ROUTES.items()}
    extra = {k: run(w, v) for k, v in EXTRA.items()}
    members = {m: {"lines": [BAR], "truth": round(float(t["rate"][IDX[u]]), 3), "golden": members_of(g)[m],
                   "family": [members_of(e)[m] for e in fam],
                   "routes": {"direct": members_of(routes["direct"])[m], "rigorous": members_of(routes["rigorous"])[m]}}
               for m, u in MEMBERS.items()}
    text = {"S1": ("what", "Q", "A tick on a review form is not always a disposal and a disposal is not always ticked, at "
                   "rates that differ from unit to unit.", 4, ["L54", "N13", "L57"]),
            "S2": ("who", "W", "A release with no record number is matched to the court register on surname, initial and "
                   "year of birth, and the conviction it picks up can be a namesake's.", 4, ["L56", "L53", "N27"])}
    stumps = {s: {"axis": text[s][0], "opens": text[s][1], "said_out_loud": text[s][2], "steps_left": text[s][3],
                  "precedents": text[s][4], "sides": {"over": members_of(over[s])},
                  "one_fact_shortcut": {"members": members_of(short[s]), "component": figs_of(short[s])[COMP[s]]}}
              for s in SIDS}
    rn = [k for k in ROUTES if k != "direct"]
    gf = figs_of(g)
    figures = [{"id": f, "block": "component" if f.startswith("C") else "ask", "golden": gf[f],
                "family": [figs_of(e)[f] for e in fam], "lattice": {k: figs_of(v)[f] for k, v in lat.items()},
                "routes": {k: figs_of(routes[k])[f] for k in rn}} for f in gf]
    figures += [{"id": "rate_%s" % m, "block": "ask", "member": m} for m in MEMBERS]
    gd = dispersion(w, g)
    spec = {"task": "task32", "v4_hardened": True, "call": "lines", "members": members, "stumps": stumps,
            "lattice": {k: members_of(v) for k, v in lat.items()},
            "falsification": {"check": "chi-square per degree of freedom of the sixteen review patterns unit by unit about "
                              "each route's reading of a tick, and of the matched rate of name-key releases across fifths "
                              "of name commonness about each route's chance matches (near one for a reading the records "
                              "bear out)", "observes_target": False, "truth": 1.0, "golden": round(gd[0], 3),
                              "rivals": {k: round(dispersion(w, routes[k])[0], 3) for k in routes}},
            "run_routes": {"generous": members_of(routes["generous"]), "hedge": members_of(routes["hedge"]),
                           "cutoff": members_of(routes["cutoff"]),
                           "calibrated": {"none": "no file observes a disposal or whose conviction a match returned"}},
            "figures": figures}
    return spec, dict(t=t, g=g, fam=fam, lat=lat, over=over, short=short, routes=routes, extra=extra, gd=gd)


def print_detail(w, d):
    t, g = d["t"], d["g"]
    wl = np.isin(UNITS, list(MEMBERS.values()))
    print("DETAIL")
    print("totals: releases %d, offend again %d, convicted %d, out-of-court disposal %d (only route %d), name-key releases %d, "
          "matched %d, chance matches %d (not otherwise convicted %d), any tick %d, tick at last review %d" % (
              len(w["unit"]), w["offend"].sum(), w["conv"].sum(), w["ooc"].sum(), (w["ooc"] & ~w["conv"]).sum(), w["name"].sum(),
              w["matched"].sum(), w["chance"].sum(), t["chance"].sum(), (w["pat"] > 0).sum(), w["rev"][:, 3].sum()))
    phi = chance_rate(w)
    print("unit   a_fit  a_true  b_fit  b_true  chance(name-key) fitted  true")
    for u in range(U):
        nm = (w["unit"] == u) & w["name"]
        print("%-4s  %.4f  %.4f  %.3f  %.3f   %.3f  %.3f" % (UNITS[u], g["ab"][u, 0], A_FY[u] * REV_A.mean(), g["ab"][u, 1],
              B_FN[u] * REV_B.mean(), phi[nm].mean(), (1 - np.exp(-w["lam"][nm])).mean()))
    cols = [("truth", t), ("gold", g), ("S1", d["lat"]["S1"]), ("S2", d["lat"]["S2"]), ("both", d["lat"]["S1+S2"]),
            ("ovS1", d["over"]["S1"]), ("ovS2", d["over"]["S2"]), ("scS1", d["short"]["S1"]), ("scS2", d["short"]["S2"])]
    cols += [(k[:9], v) for k, v in d["routes"].items() if k not in ("direct", "hedge")]
    cols += [(k.replace(" ", "")[:9], v) for k, v in d["extra"].items() if k not in ("S1 last review", "S1 two ticks", "S2 numbered only", "S2 type gap")]
    fam = np.array([e["rate"] for e in d["fam"]])
    print("%-3s %5s | %s" % ("u", "sprd", " ".join("%9s" % c[0] for c in cols)))
    for u in range(U):
        tag = [m for m, x in MEMBERS.items() if x == UNITS[u]]
        print("%-3s %5.2f | %s %s" % (UNITS[u], np.abs(fam[:, u] - g["rate"][u]).max(), " ".join("%9.2f" % c[1]["rate"][u] for c in cols),
                                     tag[0] if tag else ""))
    for f in ("ooc", "own"):
        print("%-7s | %s | family %.0f..%.0f" % (f, " ".join("%9.0f" % c[1][f].sum() for c in cols),
              min(e[f].sum() for e in d["fam"]), max(e[f].sum() for e in d["fam"])))
    print("over the bar of %.1f on the watch list: " % BAR + "; ".join("%s %s" % (c[0], ",".join(
        m for m, x in MEMBERS.items() if c[1]["rate"][IDX[x]] >= BAR) or "none") for c in cols))
    print("variant deviations on the watch list (points): " + "; ".join(
        "%s %s" % (",".join("%s=%s" % kv for kv in v.items()), np.round((fam[i] - g["rate"])[wl], 2)) for i, v in enumerate(VARIANTS)))
    print("dispersion golden %s; %s" % (np.round(d["gd"], 2), {k: [round(float(x), 2) for x in dispersion(w, v)] for k, v in
          list(d["lat"].items()) + list(d["routes"].items()) + list(d["extra"].items())}))


def seeds(n):
    wl = [IDX[u] for u in MEMBERS.values()]
    print("golden minus truth on other seeds (points; G W Q V P K), the set over the bar, and the two components against the truth")
    for s in range(n):
        w = world(SEED + 1 + s)
        t, g = truth(w), run(w, {})
        over = lambda e: ",".join(m for m, x in MEMBERS.items() if e["rate"][IDX[x]] >= BAR)
        print("seed %d: %s over the bar %s (truth %s)  C1 %.0f/%.0f  C2 %.0f/%.0f" % (
            SEED + 1 + s, np.round((g["rate"] - t["rate"])[wl], 2), over(g), over(t), g["ooc"].sum(), t["ooc"].sum(),
            g["own"].sum(), t["own"].sum()))


if __name__ == "__main__":
    if os.environ.get("CORE_SEEDS"):
        seeds(int(os.environ["CORE_SEEDS"]))
        sys.exit(0)
    W_ = world()
    SPEC, DETAIL = build_spec(W_)
    if os.environ.get("CORE_DETAIL"):
        print_detail(W_, DETAIL)
    import corelib  # noqa: E402
    sys.exit(corelib.run(SPEC))
