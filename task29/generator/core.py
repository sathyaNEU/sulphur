#!/usr/bin/env python3
"""task29 core: the 2027 credit default rate of six origination channels of an unsecured personal lender,
forecast on the reference applicants (January 2024 to November 2025) under the 2027 Lending Standard.

The world's process, on arrays (standard library and numpy only, seeded):
  applications arrive through six channels (branch, online, broker, comparison sites, motor dealers, retail
  partners); a scorecard bands them (decline under 560, refer 560 to 619, automatic approval from 620); the
  refer band of four channels is decided by Credit Hub underwriters drawn by rota inside two hubs, each with
  a strictness of their own, on information the record never holds, and every referral they decline is
  offered a starter loan (a fifth of the amount, weekly instalments) with no further assessment; income for
  the affordability test is
  evidenced by whoever introduced the application, to that introducer's own convention, and an introducer's
  customers carry heavier commitments against income than the direct channels', by a clientele of its own;
  application fraud runs through the remote channels and the investigations register confirms only what its
  triggers reach.

Three judgments, each an estimator on its own records:
  S1 (who)      the refer band approved automatically: the default rate of everyone referred, from both
                books together. Across underwriters of different strictness the standard-loan defaults per
                referral, plus the starter-loan outcomes per referral times one ratio between the two
                products' clocks, is a single figure per channel and hub; the ratio is fitted from that
  S2 (what)     which recorded defaults are credit: the fraud share of each cell's defaults, fitted as a
                mixture of two payment-count profiles anchored on the face-to-face channels and the rings
  S3 (against)  whose income standard: each introducer's convention against the hub's, recovered from
                customers evidenced by two sources and adjusted over the whole web of pairs, then the 45 per
                cent affordability test re-run on the hub's basis

Nothing here reads a prompt or solves a task: it is arithmetic on this world's arrays, checked by corelib.
"""
import os
import sys

os.environ.setdefault("VECLIB_MAXIMUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")

import numpy as np  # noqa: E402

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".claude", "skills",
                                "stumping"))
import corelib  # noqa: E402

SEED = 29291
DIAG = bool(os.environ.get("CORE_DIAG"))

CH = ["branch", "online", "broker", "comparison", "motor", "retail"]
NCH = [220000, 150000, 130000, 140000, 130000, 110000]      # applications in the reference window
MU = [630.0, 655.0, 652.0, 682.0, 684.0, 682.0]             # mean application score
SD_SCORE = 52.0
FR = [0.0002, 0.034, 0.0002, 0.030, 0.029, 0.030]           # application fraud per application
ALPHA = [-3.42, -2.80, -2.829, -3.017, -2.836, -2.856]       # channel level of the genuine default logit
REFER = np.array([True, False, False, True, True, True])    # channels whose refer band goes to underwriters
SLOPE = 0.90        # logit per 40 score points
GAM = 1.8           # logit across the underwriters' private ranking (0 best, 1 worst)
THETA = 2.60        # logit per 10 points of hub-basis debt-to-income above DTI0
DTI0 = 0.38
CAP = 0.45          # the affordability cap, debt service to verified net income
PHI = np.array([0.85, 0.0, 0.0, 0.70, 0.55, 0.65])          # take-up of the starter loan by a declined referral
R_CB = 1.75         # one borrower's chance of default on the standard loan, as a ratio to the starter loan's
ARR = 3.5           # starter accounts ever two instalments behind, as a multiple of those that default
SOUTH = 0.22
H_SHARE = 0.17      # referrals that fail a mandatory check: declined by every underwriter
H_LEVEL = -0.30     # their default logit at the refer band's typical case
H_SOFT = 0.25       # how much of what tells the others apart still tells them apart
H_REF = -2.00       # the refer band's typical default logit
TAU_N = (0.30, 0.67, 1.10, 1.0)    # northern hub underwriters: strictness = lo + width * Beta(a, b)
TAU_S = (0.24, 0.68, 1.0, 1.1)     # southern hub
# payments made before the default, bins 0,1,2,3,4,5,6+
C_T = np.array([[.05, .06, .07, .085, .09, .09, .555],      # genuine, refer band
                [.05, .06, .07, .085, .09, .09, .555],      # genuine, 620 to 679
                [.05, .06, .07, .085, .09, .09, .555]])     # genuine, 680 and over
F_T = np.array([.28, .24, .18, .11, .07, .05, .07])         # application fraud
K_GEN = np.array([.935, .050, .012, .003])                  # linked-application cluster: 1, 2, 3-4, 5+
K_FRD = np.array([.30, .10, .20, .40])
NB, NFEED, NDEAL, NRET = 130, 4, 80, 60                     # brokers, income feeds, motor dealers, retailers
LEAN = (0.50, 0.35, 0.30)   # brokers, dealers, retailers: the share whose process lets through under half of it
STEEP = 2.0         # how far accredited processes sit toward either end (1 is even across introducers)
# who an introducer's customers are, by type (brokers, feeds, dealers, retailers), in log points of the true ratio:
MIX = (0.04, 0.02, 0.03, 0.02)      # how much heavier their commitments run against income than the direct channels'
MIX_SD = (0.08, 0.03, 0.04, 0.04)   # how far one introducer's clientele sits from the next (brokers specialise most)
SRC_HUB, SRC_BRANCH = 0, 1
NU_SD = 0.02        # customer-to-customer scatter of one introducer's convention, log income
LINES = {"branch": [6.0, 7.25],  "online": [3.25, 4.0], "broker": [3.25, 4.0],     # trigger, limit (RAS 2027)
         "comparison": [4.5, 5.0], "motor": [3.25, 3.75], "retail": [5.0, 5.5]}


def phi(z):
    """Standard normal distribution function, vectorised (Abramowitz and Stegun 7.1.26)."""
    x = np.asarray(z, float) / np.sqrt(2.0)
    s = np.sign(x)
    x = np.abs(x)
    t = 1.0 / (1.0 + 0.3275911 * x)
    y = 1.0 - (((((1.061405429 * t - 1.453152027) * t) + 1.421413741) * t - 0.284496736) * t + 0.254829592) \
        * t * np.exp(-x * x)
    return 0.5 * (1.0 + s * y)


def draw_cat(rng, probs, size):
    return np.searchsorted(np.cumsum(probs), rng.random(size), side="right").clip(0, len(probs) - 1)


def sub(seed, k):
    """A stream of its own for a draw the main stream never made, so every other draw keeps its place."""
    return np.random.default_rng([seed, 6007, k])


def lets_through(place, lean, steep):
    """How much of the income the Northmere basis leaves out (pay before deductions, variable pay, other
    household income) an introducer's accredited process lets through, 0 to 1. It runs smoothly across the
    introducers of a type: place is the introducer's standing among them (uniform), lean the share of the type
    letting through under half."""
    z = np.log(place / (1.0 - place)) - np.log(lean / (1.0 - lean))
    return 1.0 / (1.0 + np.exp(-steep * z))


def soft_floor(x, knee=0.12):
    """A ratio cannot fall to nothing: below the knee the low tail is bent smoothly toward zero and never reaches
    it (the same value and slope at the knee, so no value gathers anywhere)."""
    return np.where(x < knee, knee * np.exp((np.minimum(x, knee) - knee) / knee), x)


def build_world(seed=SEED):
    rng = np.random.default_rng(seed)
    n = sum(NCH)
    ch = np.repeat(np.arange(6), NCH)
    fraud = rng.random(n) < np.array(FR)[ch]
    score = rng.normal(np.array(MU)[ch], SD_SCORE)
    built = rng.normal(668.0, 34.0, int(fraud.sum()))     # an application fraud is built to clear the cut-off:
    short = built < 620.0                                 # one that would fall short is reworked until it does,
    built[short] = 620.0 + sub(seed, 1).gamma(2.0, 4.0, int(short.sum()))   # and lands a few points over it
    score[fraud] = built
    band = np.where(score >= 620, 2, np.where(score >= 560, 1, 0))
    sband = np.where(score >= 680, 2, np.where(score >= 620, 1, 0))
    south = rng.random(n) < 0.42
    u = rng.random(n)
    dti = soft_floor(rng.normal(0.34, 0.085, n))
    fd = soft_floor(rng.normal(0.27, 0.05, int(fraud.sum())))
    dti[fraud] = 0.44 - np.abs(0.44 - fd)                 # built to pass the affordability test with room

    # who evidenced the income: hub 0, branch 1, brokers, comparison-site income feeds, motor dealers, retailers
    o_b, o_f, o_d, o_r = 2, 2 + NB, 2 + NB + NFEED, 2 + NB + NFEED + NDEAL
    nsrc = o_r + NRET
    # An introducer's income figure against the hub's, in log points. Every accredited process lets a little
    # through (rounding up, allowances: base); counting pay before deductions, variable pay and other household
    # income in full would put the figure at full; each process lets through its own share of that, and the
    # share runs smoothly from next to nothing to nearly all of it across the introducers of a type.
    delta = np.zeros(nsrc)
    steeps = np.broadcast_to(np.asarray(STEEP, float), (3,))
    for (lo, hi), k, lean, steep, lows, tops in (((o_b, o_f), NB, LEAN[0], steeps[0], None, (0.28, 0.45)),
                                                 ((o_d, o_r), NDEAL, LEAN[1], steeps[1], (0.01, 0.05), (0.24, 0.40)),
                                                 ((o_r, nsrc), NRET, LEAN[2], steeps[2], (0.01, 0.05), (0.25, 0.42))):
        place = rng.random(k)
        base = np.abs(rng.normal(0.02, 0.01, k)) if lows is None else rng.uniform(lows[0], lows[1], k)
        full = rng.uniform(tops[0], tops[1], k)
        delta[lo:hi] = base + lets_through(place, lean, steep) * (full - base)
    delta[o_f:o_d] = [0.03, 0.30, 0.36, 0.42]
    w_b = 1.0 / (np.arange(NB) + 6.0) ** 0.9
    w_d = 1.0 / (np.arange(NDEAL) + 8.0) ** 0.7
    w_r = 1.0 / (np.arange(NRET) + 8.0) ** 0.7
    w_f = np.array([.20, .30, .30, .20])
    src = np.zeros(n, int)
    src[ch == 0] = SRC_BRANCH
    m = ch == 2
    src[m] = o_b + draw_cat(rng, w_b / w_b.sum(), int(m.sum()))
    m = (ch == 3) & (rng.random(n) < 0.85)
    src[m] = o_f + draw_cat(rng, w_f, int(m.sum()))
    m = ch == 4
    src[m] = o_d + draw_cat(rng, w_d / w_d.sum(), int(m.sum()))
    m = ch == 5
    src[m] = o_r + draw_cat(rng, w_r / w_r.sum(), int(m.sum()))
    intro = src >= 2
    # who an introducer's customers are: people who come through a broker, a comparison site, a dealer or a shop
    # carry heavier commitments against income than the people who walk into a branch or apply direct, by a
    # little for every type and by a clientele of its own for every introducer
    mix = np.zeros(nsrc)
    for k, ((lo, hi), lift, wide) in enumerate(zip(((o_b, o_f), (o_f, o_d), (o_d, o_r), (o_r, nsrc)), MIX, MIX_SD)):
        mix[lo:hi] = lift + sub(seed, 2 + k).normal(0.0, 1.0, hi - lo) * wide
    dti = np.where(fraud, dti, dti * np.exp(mix[src]))
    nu = np.where(intro, rng.normal(0.0, NU_SD, n), 0.0)
    dti_rec = dti * np.exp(-(delta[src] + nu))
    dti_rec[fraud] = dti[fraud]
    rec_pass = dti_rec <= CAP
    true_pass = dti <= CAP

    logit = (np.array(ALPHA)[ch] + SLOPE * (620.0 - score) / 40.0 + SOUTH * south
             + THETA * np.maximum(0.0, dti - DTI0) / 0.10)
    hard = (band == 1) & (rng.random(n) < H_SHARE)     # fails a mandatory check if a person looks
    logit = logit + GAM * (u - 0.5)
    logit = np.where(hard, H_LEVEL + H_SOFT * (logit - H_REF), logit)
    pdef = 1.0 / (1.0 + np.exp(-logit))
    ystar = rng.random(n) < pdef
    ystar[fraud] = True                                # an application fraud is never repaid in full
    t = np.zeros(n, int)
    for s in range(3):
        m = (~fraud) & (sband == s)
        t[m] = draw_cat(rng, C_T[s], int(m.sum()))
    t[fraud] = draw_cat(rng, F_T, int(fraud.sum()))
    kg = draw_cat(rng, K_GEN, n)
    kg[fraud] = draw_cat(rng, K_FRD, int(fraud.sum()))

    # the Credit Hub: 34 underwriters in the north, 30 in the south, each with a strictness of their own
    n_n, n_s = 34, 30
    tau = np.concatenate([TAU_N[0] + TAU_N[1] * rng.beta(TAU_N[2], TAU_N[3], n_n),
                          TAU_S[0] + TAU_S[1] * rng.beta(TAU_S[2], TAU_S[3], n_s)])
    uwhub = np.concatenate([np.zeros(n_n, int), np.ones(n_s, int)])
    load = rng.uniform(0.6, 1.4, n_n + n_s)
    isref = (band == 1) & REFER[ch]
    uw = np.full(n, -1)
    for h, (lo, hi) in enumerate([(0, n_n), (n_n, n_n + n_s)]):
        m = isref & (south == bool(h))
        uw[m] = lo + draw_cat(rng, load[lo:hi] / load[lo:hi].sum(), int(m.sum()))
    approved = isref & ~hard & (u + rng.normal(0.0, 0.07, n) < tau[np.maximum(uw, 0)])
    booked = rec_pass & ((band == 2) | approved)
    bad = booked & ystar
    big = rng.random(n) < 0.5
    investigated = bad & (((t <= 1) & big) | (kg == 3))
    confirmed = investigated & fraud & (rng.random(n) < 0.85)

    # every referral the hub declines is offered the starter loan with no further assessment: a fifth of the
    # amount, weekly instalments, so one borrower defaults on it less often than on the standard loan
    declined = isref & rec_pass & ~approved
    cb = declined & (rng.random(n) < PHI[ch])
    ucb = rng.random(n)
    cb_bad = cb & (ucb < pdef / R_CB)
    cb_arr = cb & (ucb < np.minimum(1.0, ARR * pdef / R_CB))

    # customers evidenced twice inside 120 days: first by an introducer, then by whoever they went to next
    # (a decline on the hub's own verification locks the customer out for the 120 days, so the hub is only
    # ever the second reading, and a broker's customer seldom comes back direct)
    sel = intro & (~fraud) & (rng.random(n) < np.where(rec_pass, 0.02, 0.50))
    ia = np.flatnonzero(sel)
    mm = len(ia)
    pa = src[ia]
    ta = np.searchsorted([o_f, o_d, o_r], pa, side="right")          # 0 broker, 1 feed, 2 dealer, 3 retailer
    nxt = np.array([[.03, .57, .25, .09, .06],                       # then: hub, broker, feed, dealer, retailer
                    [.30, .35, .15, .12, .08],
                    [.25, .20, .15, .25, .15],
                    [.30, .12, .18, .12, .28]])
    r = rng.random(mm)
    tb = (r[:, None] >= np.cumsum(nxt[ta], axis=1)).sum(axis=1).clip(0, 4)
    pb = np.zeros(mm, int)
    for k, (off, wts) in enumerate([(o_b, w_b / w_b.sum()), (o_f, w_f), (o_d, w_d / w_d.sum()),
                                    (o_r, w_r / w_r.sum())]):
        q = tb == k + 1
        pb[q] = off + draw_cat(rng, wts, int(q.sum()))
    gap = (delta[pa] + nu[ia]) - (delta[pb] + np.where(pb >= 2, rng.normal(0.0, NU_SD, mm), 0.0)) \
        + rng.normal(0.0, 0.03, mm)
    keep = pa != pb
    half = rng.random(n) < 0.5
    return dict(n=n, ch=ch, fraud=fraud, score=score, band=band, sband=sband, south=south, u=u, dti=dti,
                src=src, intro=intro, delta=delta, dti_rec=dti_rec, rec_pass=rec_pass, true_pass=true_pass,
                pdef=pdef, ystar=ystar, t=t, kg=kg, tau=tau, uwhub=uwhub, isref=isref, uw=uw,
                approved=approved, booked=booked, bad=bad, investigated=investigated, confirmed=confirmed,
                declined=declined, hard=hard, cb=cb, cb_bad=cb_bad, cb_arr=cb_arr, pa=pa[keep], pb=pb[keep], gap=gap[keep],
                pfirst=rec_pass[ia][keep], phalf=rng.random(int(keep.sum())) < 0.5, half=half, nsrc=nsrc,
                types=[(o_b, o_f), (o_f, o_d), (o_d, o_r), (o_r, nsrc)],
                ia=ia[keep], big=big, nu=nu, n_uw=(n_n, n_s), load=load)   # hand-over keys for the build, no draw


# ---------------------------------------------------------------------------------------------- S3: whose income
def fit_delta(W, shrink=True, pass_only=False, chain=False, trim=False, pmask=None):
    """Each source's income convention against the hub's, from customers evidenced by two sources: least squares
    over the whole web of pairs with the hub held at zero, then each introducer shrunk to its type by its pairs."""
    m = np.ones(len(W["gap"]), bool) if pmask is None else pmask.copy()
    if pass_only:
        m &= W["pfirst"]
    lo_f, hi_f = W["types"][1]
    if chain:                                   # only the pairs with a feed or the hub at one end
        feed = lambda x: (x >= lo_f) & (x < hi_f)   # noqa: E731
        m &= feed(W["pa"]) | feed(W["pb"]) | (W["pb"] == SRC_HUB)
    J = W["nsrc"]
    free = np.array([j for j in range(J) if j != SRC_HUB])

    def solve(mask):
        pa, pb, gap = W["pa"][mask], W["pb"][mask], W["gap"][mask]
        L = np.zeros((J, J))
        rhs = np.zeros(J)
        np.add.at(L, (pa, pa), 1.0)
        np.add.at(L, (pb, pb), 1.0)
        np.add.at(L, (pa, pb), -1.0)
        np.add.at(L, (pb, pa), -1.0)
        np.add.at(rhs, pa, gap)
        np.add.at(rhs, pb, -gap)
        d = np.zeros(J)
        d[free] = np.linalg.solve(L[np.ix_(free, free)] + 1e-6 * np.eye(len(free)), rhs[free])
        res = gap - (d[pa] - d[pb])
        return d, np.diag(L).copy(), res
    d, deg, res = solve(m)
    if trim:                                    # refitted without the pairs more than 2.5 sd off
        keep = m.copy()
        keep[np.flatnonzero(m)[np.abs(res) > 2.5 * res.std()]] = False
        d, deg, res = solve(keep)
    s2 = float(np.var(res))
    if shrink:
        for lo, hi in W["types"]:
            idx = np.arange(lo, hi)
            ok = deg[idx] >= 30
            mean = float(d[idx][ok].mean())
            tau2 = max(float(d[idx][ok].var()) - float((s2 / deg[idx][ok]).mean()), 1e-4)
            kk = s2 / tau2
            d[idx] = (deg[idx] * d[idx] + kk * mean) / (deg[idx] + kk)
    return d, np.sqrt(s2 / 2.0), s2, deg


def afford_weight(W, mode, d=None, sig=None, hard=False, flat=None, cut=None, sig_scale=1.0):
    """The chance each application passes the 45 per cent test on the hub's income basis."""
    a = W["rec_pass"].astype(float)
    if mode == "lost":
        return a
    intro = W["intro"]
    if mode == "cut":                                   # drop the bookings recorded close under the cap
        return a * ~(intro & (W["dti_rec"] >= cut))
    if mode == "flat":                                  # one haircut for every introducer
        return a * ~(intro & (W["dti_rec"] * np.exp(flat) > CAP))
    z = np.log(CAP / W["dti_rec"]) - d[W["src"]]
    p = (z > 0).astype(float) if hard else phi(z / (sig * sig_scale))
    return a * np.where(intro, p, 1.0)


def logit_fit(X, y, w, iters=25):
    """Weighted logistic regression by iteratively reweighted least squares."""
    b = np.zeros(X.shape[1])
    for _ in range(iters):
        eta = np.clip(X @ b, -30, 30)
        mu = 1.0 / (1.0 + np.exp(-eta))
        v = np.maximum(w * mu * (1.0 - mu), 1e-12)
        H = (X * v[:, None]).T @ X + 1e-6 * np.eye(X.shape[1])
        step = np.linalg.solve(H, X.T @ (w * (y - mu)))
        b = b + step
        if np.abs(step).max() < 1e-8:
            break
    return b


def afford_post(W, g, a0, d, sig):
    """The chance of passing given the outcome as well: at one recorded figure and source, the loans that fail
    on the hub's basis default more, so a default lowers the chance and a repaid year raises it. The default
    curve is fitted per channel on the hub-basis figure (a linear spline, score band beside it)."""
    a = a0.copy()
    x = W["dti_rec"] * np.exp(d[W["src"]])
    z = np.log(CAP / W["dti_rec"]) - d[W["src"]]
    u = z / sig
    lam = np.exp(-0.5 * u * u) / np.sqrt(2.0 * np.pi) / np.maximum(phi(u), 1e-12)
    xs = CAP * np.exp(-(z + sig * lam))             # the hub-basis figure expected among those that pass

    def feats(v, sb):
        return np.column_stack([np.ones(len(v)), v, np.maximum(0.0, v - 0.30), np.maximum(0.0, v - 0.36),
                                np.maximum(0.0, v - 0.42), sb == 1, sb == 2]).astype(float)
    for c in range(len(CH)):
        m = W["booked"] & W["intro"] & (W["ch"] == c)
        if m.sum() < 500:
            continue
        sb = W["sband"][m]
        b = logit_fit(feats(x[m], sb), W["bad"][m].astype(float), g[m])
        mh = 1.0 / (1.0 + np.exp(-feats(x[m], sb) @ b))
        mp = 1.0 / (1.0 + np.exp(-feats(xs[m], sb) @ b))
        ratio = np.where(W["bad"][m], mp / np.maximum(mh, 1e-9), (1.0 - mp) / np.maximum(1.0 - mh, 1e-9))
        a[m] = np.clip(a0[m] * ratio, 0.0, 1.0)
    return a


# ------------------------------------------------------------------------------------------ S2: which are credit
def fit_fraud(W, a=None, anchor=(0, 2), merged=False, pooled=False, f_conf=False, upper=False, screen=3.84, mask=None,
              kpool=False, bins=None, lk2=False, conf_one=True, anchor_kgmax=0, weights="kept", groups=1,
              one_share=False):
    """The chance each application is genuine: a two-profile mixture of the payments made before default,
    fitted on the accounts weighted by their chance of passing the hub's affordability test (a), so the fraud
    share is the share among the defaults the 2027 book keeps. The switches are the conventions a rebuild could
    take: the anchor channels, the payment bins (merged, bins), the score bands (pooled, upper), the profile's
    cases (f_conf), the linked classes (kpool, lk2), the screen, a confirmed case left at its fitted chance
    (conf_one False), anchors linked to fewer than four (anchor_kgmax 2), and the population the mixture is
    fitted on: weights "all" is every booked default at full weight, groups k gives the accounts in each of k
    equal bands of the chance of passing a share of their own."""
    n = W["n"]
    sub = np.ones(n, bool) if mask is None else mask
    booked, bad = W["booked"] & sub, W["bad"] & sub
    ch, kg, conf = W["ch"], W["kg"], W["confirmed"]
    sb = np.zeros(n, int) if pooled else W["sband"]
    if bins is not None:
        tb = np.asarray(bins)[W["t"]]
        nb = int(max(bins)) + 1
    else:
        tb = np.minimum(W["t"], 4) if merged else W["t"]
        nb = 5 if merged else 7
    a = np.ones(n) if a is None else a
    fw = a if weights == "kept" else np.ones(n)      # the weight each account carries in the fit
    kc = np.where(kg == 3, 3, 0) if lk2 else (np.where(kg == 2, 1, kg) if kpool else kg)   # kpool: 2 to 4 as one
    q = np.minimum(groups - 1, np.floor(a * groups).astype(int))     # equal bands of the chance of passing
    cell = (ch * 12 + kc * 3 + W["sband"]) * groups + q
    ncell = 72 * groups
    H = np.zeros((ncell, nb))
    np.add.at(H, (cell[bad], tb[bad]), fw[bad])
    C = np.zeros((3, nb))
    am = bad & (kg <= anchor_kgmax) & np.isin(ch, anchor)
    np.add.at(C, (sb[am], tb[am]), fw[am])
    if pooled:
        C[1] = C[2] = C[0]
    for r_ in (0, 2):                              # a score band the anchor does not lend in takes its neighbour's
        if C[r_].sum() < 300:
            C[r_] = C[1]
    C = (C + 0.5) / (C + 0.5).sum(axis=1, keepdims=True)
    fm = bad & (kg == 3) & (conf if f_conf else True)
    Fh = np.bincount(tb[fm], minlength=nb) + 0.5
    Fh = Fh / Fh.sum()
    grid = np.linspace(0.0, 1.0, 501)
    csb = (np.arange(ncell) // groups) % 3
    cch = (np.arange(ncell) // groups) // 12
    mix = grid[:, None, None] * Fh[None, None, :] + (1.0 - grid)[:, None, None] * C[None, csb, :]
    ll = (H[None, :, :] * np.log(mix)).sum(axis=2)
    if upper:                                     # one mixing weight for the two score bands from 620 up
        l3 = ll.reshape(501, 24, 3, groups)
        l3[:, :, 1] = l3[:, :, 2] = l3[:, :, 1] + l3[:, :, 2]
        ll = l3.reshape(501, ncell)
    if one_share:                                 # one mixing weight for a whole channel, whatever the links
        for c in range(len(CH)):
            ll[:, cch == c] = ll[:, cch == c].sum(axis=1, keepdims=True)
    pi = grid[np.argmax(ll, axis=0)]
    pi[2.0 * (ll.max(axis=0) - ll[0]) < screen] = 0.0   # a cell not told from pure credit carries no fraud share
    pi[np.isin(cch, anchor)] = 0.0                # the anchor channels' unconfirmed defaults are credit
    pf = np.zeros(n)
    num = pi[cell[bad]] * Fh[tb[bad]]
    pf[bad] = num / (num + (1.0 - pi[cell[bad]]) * C[W["sband"][bad], tb[bad]])
    if conf_one:
        cf, un = bad & conf, bad & ~conf        # a confirmed case is fraud; the cell's fitted total stands
        tot = np.bincount(cell[bad], weights=(fw * pf)[bad], minlength=ncell)
        su = np.bincount(cell[un], weights=(fw * pf)[un], minlength=ncell)
        scale = np.clip((tot - np.bincount(cell[cf], weights=fw[cf], minlength=ncell)) / np.maximum(su, 1e-9),
                        0.0, None)
        pf[un] = np.minimum(1.0, pf[un] * scale[cell[un]])
        pf[cf] = 1.0
    fb = np.bincount(cell[bad], weights=(fw * pf)[bad], minlength=ncell)
    nbk = np.bincount(cell[booked], weights=fw[booked], minlength=ncell)
    prior = np.minimum(1.0, fb / np.maximum(nbk, 1.0))
    g = 1.0 - prior[cell]                         # applications never booked: their cell's share of the booked
    g[booked & ~bad] = 1.0                        # an account that is repaying is genuine
    g[bad] = 1.0 - pf[bad]
    return g, dict(pi=pi, C=C, Fh=Fh, nb=nb, tb=tb, cell=cell, ll=ll, cch=cch)


def fraud_weight(W, mode, a=None, tcut=1, **kw):
    if mode == "gold":
        return fit_fraud(W, a=a, **kw)[0]
    g = 1.0 - W["confirmed"].astype(float)
    if mode == "raw":
        return np.ones(W["n"])
    if mode == "cut":                                   # every default with so few payments is fraud
        g[W["bad"] & (W["t"] <= tcut)] = 0.0
    elif mode == "over":
        g[W["bad"] & ((W["t"] <= 5) | (W["kg"] >= 1))] = 0.0
    elif mode == "cal":                                 # the investigated cases' confirmation rate, carried
        rate = np.bincount(W["ch"][W["confirmed"]], minlength=6) / \
            np.maximum(np.bincount(W["ch"][W["investigated"]], minlength=6), 1)      # channel by channel
        m = W["bad"] & ((W["t"] <= 1) | (W["kg"] == 3)) & ~W["confirmed"]
        g[m] = 1.0 - rate[W["ch"][m]]
    return g


# --------------------------------------------------------------------------------- S1: the refer band, automatic
def refer_tables(W, w, mask=None):
    """Per underwriter and refer channel, weighted: referred, approved, defaults on the standard loan, starter
    loans taken by the declined, defaults on those, and those ever two instalments behind."""
    ref = W["isref"] & W["rec_pass"]
    if mask is not None:
        ref = ref & mask
    ci = np.searchsorted(np.flatnonzero(REFER), W["ch"])
    nu_ = len(W["tau"])
    key = W["uw"] * 4 + ci

    def tab(m):
        return np.bincount(key[m], weights=w[m], minlength=nu_ * 4).reshape(nu_, 4)
    ap = ref & W["approved"]
    return (tab(ref), tab(ap), tab(ap & W["bad"]), tab(ref & W["cb"]), tab(ref & W["cb_bad"]),
            tab(ref & W["cb_arr"]))


def fit_refer(W, w, split="slope", r_by="pooled", phi_by="channel", outcome="arrears", mask=None, r_scale=1.0,
              rw=None, r_se=0.0):
    """The default rate of everyone referred, from both books. An underwriter's referrals default on the
    standard book if approved and on the starter book if declined, so across underwriters of different
    strictness the standard defaults per referral, plus the starter defaults per referral (grossed for take-up)
    times the ratio between the two clocks, is one figure per channel and hub: the ratio is what makes it
    constant, and the constant is the rate with everyone approved. The ratio is fitted on the referrals weighted
    as the rate is (w), or on the weights rw where a rebuild fits it on another population; split "iv" takes each
    underwriter's approval share from one random half of the referrals and the two books' counts from the
    other, both ways round; r_se moves the fitted ratio by that many of its own standard errors (jackknife over
    underwriters)."""
    hub = W["uwhub"]

    def tables(wt, msk):
        E, A, N, K, Md, Ma = refer_tables(W, wt, msk)
        M = Ma if outcome == "arrears" else Md       # the starter book's outcome the ratio is fitted on
        phi = np.zeros_like(E)
        for h in (0, 1):
            j = hub == h
            src = (j if phi_by == "hub" else slice(None))
            phi[j] = (K[src].sum(axis=0) / np.maximum((E - A)[src].sum(axis=0), 1e-9))[None, :]
        if phi_by == "uwch":                         # each underwriter's own take-up in each channel
            own = K / np.maximum(E - A, 1e-9)
            phi = np.where(((E - A) > 1e-9) & (own > 0.0), own, phi)
        elif phi_by == "pooled":                     # one take-up for every channel
            phi = np.full_like(E, K.sum() / max((E - A).sum(), 1e-9))
        elif phi_by == "uw":                         # each underwriter's own, over the channels together
            phi = np.repeat((K.sum(axis=1) / np.maximum((E - A).sum(axis=1), 1e-9))[:, None], E.shape[1], axis=1)
        return E, A, N, K, M, phi, M / np.maximum(phi, 1e-9)

    E, A, N, K, M, phi, Cp = tables(w, mask)
    Er, Ar, Nr, _, _, _, Cpr = (E, A, N, K, M, phi, Cp) if rw is None else tables(rw, mask)
    p = Ar.sum(axis=1) / np.maximum(Er.sum(axis=1), 1e-9)
    if split == "iv":
        hA = W["half"] if mask is None else (W["half"] & mask)
        hB = ~W["half"] if mask is None else (~W["half"] & mask)
        halves = []
        for m1, m2 in ((hA, hB), (hB, hA)):
            t1, t2 = tables(w if rw is None else rw, m1), tables(w if rw is None else rw, m2)
            halves.append((t1[1].sum(axis=1) / np.maximum(t1[0].sum(axis=1), 1e-9), t2[0], t2[2], t2[6]))

    def ratio(hs, cs, drop=-1):
        num = den = 0.0
        for h in hs:
            idx = np.flatnonzero((hub == h) & (np.arange(len(hub)) != drop))
            order = idx[np.argsort(p[idx])]
            k = len(order) // (3 if split == "tercile" else 2)
            S, L = order[:k], order[-k:]
            for c in cs:
                if split == "slope":            # every underwriter, the approval share as the instrument
                    e = Er[idx, c]
                    pm = (e * p[idx]).sum() / e.sum()
                    num += ((p[idx] - pm) * Nr[idx, c]).sum()
                    den -= ((p[idx] - pm) * Cpr[idx, c]).sum()
                elif split == "iv":
                    for pp, En, Nn, Cpn in halves:
                        e = En[idx, c]
                        pm = (e * pp[idx]).sum() / e.sum()
                        num += ((pp[idx] - pm) * Nn[idx, c]).sum()
                        den -= ((pp[idx] - pm) * Cpn[idx, c]).sum()
                else:
                    eS, eL = Er[S, c].sum(), Er[L, c].sum()
                    wt = 1.0 / (1.0 / eS + 1.0 / eL)
                    num += wt * (Nr[L, c].sum() / eL - Nr[S, c].sum() / eS)
                    den += wt * (Cpr[S, c].sum() / eS - Cpr[L, c].sum() / eL)
        return num / den
    chans = range(4)
    if r_by == "hub":
        r = {(c, h): ratio([h], chans) for h in (0, 1) for c in chans}
    elif r_by == "channel":
        r = {(c, h): ratio([0, 1], [c]) for h in (0, 1) for c in chans}
    elif r_by == "shrunk":                      # a ratio per channel, drawn to the pooled one by its own error
        r0 = ratio([0, 1], chans)               # (jackknife over underwriters, moment estimate of the spread)
        rc = np.array([ratio([0, 1], [c]) for c in chans])
        nu_ = len(hub)
        jk = np.array([[ratio([0, 1], [c], drop=i) for c in chans] for i in range(nu_)])
        v = (nu_ - 1.0) / nu_ * ((jk - jk.mean(axis=0)) ** 2).sum(axis=0)
        wt = 1.0 / v
        q = float((wt * (rc - (wt * rc).sum() / wt.sum()) ** 2).sum())
        tau2 = max(0.0, (q - (len(rc) - 1)) / (wt.sum() - (wt ** 2).sum() / wt.sum()))
        rs = (rc * tau2 + r0 * v) / (tau2 + v)
        r = {(c, h): float(rs[c]) for h in (0, 1) for c in chans}
        jk0 = np.array([ratio([0, 1], chans, drop=i) for i in range(nu_)])
        extra = dict(rc=rc, se=np.sqrt(v), q=q, tau2=tau2,
                     se0=float(np.sqrt((nu_ - 1.0) / nu_ * ((jk0 - jk0.mean()) ** 2).sum())))
    else:
        r = dict.fromkeys([(c, h) for h in (0, 1) for c in chans], ratio([0, 1], chans))
    r = {k_: v_ * r_scale for k_, v_ in r.items()}       # r_scale: the fitted ratio moved, for the forcing block
    if r_se:
        jk_ = np.array([ratio([0, 1], chans, drop=i) for i in range(len(hub))])
        se_ = float(np.sqrt((len(hub) - 1.0) / len(hub) * ((jk_ - jk_.mean()) ** 2).sum()))
        r = {k_: v_ + r_se * se_ for k_, v_ in r.items()}
    out = np.zeros(4)
    for c in chans:
        out[c] = sum(N[hub == h, c].sum() + r[(c, h)] * Cp[hub == h, c].sum() for h in (0, 1)) / E[:, c].sum()
    info = dict(E=E, A=A, N=N, K=K, M=M, p=p, phi=phi, r=r)
    if r_by == "shrunk":
        info.update(extra)
    return out, info


def refer_rate(W, w, mode, lenient=0.80, **kw):
    E, A, N, K, M, Ma = refer_tables(W, w)
    over = N.sum(axis=0) / A.sum(axis=0)
    if mode == "lost":                                   # the approved loans' rate for everyone referred
        return over
    if mode == "gold":
        if kw.get("rw") == "recorded":                   # the ratio fitted on the referrals as recorded, the
            kw = dict(kw, rw=1.0 - W["confirmed"])       # confirmed frauds out
        return fit_refer(W, w, **kw)[0]
    p = A.sum(axis=1) / E.sum(axis=1)
    if mode == "short":                                  # the lenient underwriters' approvals read raw
        j = p >= lenient
        if j.sum() < 3:                                  # fewer than three so lenient: the three most lenient
            j = p >= np.sort(p)[-3]
        return N[j].sum(axis=0) / A[j].sum(axis=0)
    if mode == "lenient":                                # the k most lenient underwriters: their approvals alone,
        j = np.zeros(len(p), bool)                       # or with their declines at the starter book's default
        j[np.argsort(p)[-int(kw.get("k", 6)):]] = True   # or arrears rate
        fill = kw.get("fill", "none")
        if fill == "none":
            return N[j].sum(axis=0) / A[j].sum(axis=0)
        st = (M if fill == "default" else Ma)[j].sum(axis=0) / np.maximum(K[j].sum(axis=0), 1e-9)
        return (N[j].sum(axis=0) + (E - A)[j].sum(axis=0) * st) / E[j].sum(axis=0)
    if mode == "mid":                                    # halfway between the starter book's two readings
        st = 0.5 * (M.sum(axis=0) + Ma.sum(axis=0)) / K.sum(axis=0)
        return (N.sum(axis=0) + (E - A).sum(axis=0) * st) / E.sum(axis=0)
    if mode == "extrap":                                 # the standard book alone: defaults per referral against
        hub = W["uwhub"]                                 # the approval share across underwriters, a quadratic
        out = np.zeros(4)                                # with a hub level, carried to everyone approved
        for c in range(4):
            X = np.column_stack([hub == 0, hub == 1, p, p * p] if kw.get("form", "quad") == "quad"
                                else [hub == 0, hub == 1, p]).astype(float)
            ww = E[:, c]
            y = N[:, c] / np.maximum(E[:, c], 1e-9)
            b = np.linalg.solve((X * ww[:, None]).T @ X + 1e-9 * np.eye(X.shape[1]), X.T @ (ww * y))
            at1 = np.array([[1, 0, 1, 1], [0, 1, 1, 1]], float)[:, :X.shape[1]]
            eh = np.array([E[hub == 0, c].sum(), E[hub == 1, c].sum()])
            out[c] = float((at1 @ b) @ eh / eh.sum())
        return out
    if mode == "raw":                                    # the declined at their starter-loan rate, as recorded
        return (N.sum(axis=0) + (E - A).sum(axis=0) * M.sum(axis=0) / K.sum(axis=0)) / E.sum(axis=0)
    if mode == "over":                                   # the declined at their starter loans' arrears rate
        return (N.sum(axis=0) + (E - A).sum(axis=0) * Ma.sum(axis=0) / K.sum(axis=0)) / E.sum(axis=0)
    if mode == "cal":                                    # the starter rate scaled by the two books' rates,
        hub = W["uwhub"]                                 # matched by channel and hub
        num = np.zeros(4)
        for h in (0, 1):
            j = hub == h
            k_ = (N[j].sum(axis=0) / A[j].sum(axis=0)) / (M[j].sum(axis=0) / K[j].sum(axis=0))
            num += N[j].sum(axis=0) + k_ * (E - A)[j].sum(axis=0) * M[j].sum(axis=0) / K[j].sum(axis=0)
        return num / E.sum(axis=0)
    raise ValueError(mode)


# ------------------------------------------------------------------------------------------------------ assembly
def assemble(W, g, a, bref, denom="chance"):
    """Expected genuine defaults over expected genuine approvals: each account weighted by its chance of being
    genuine times its chance of passing on the hub's basis (denom "full": the frauds taken out of the accounts
    at full weight, whatever their chance of passing)."""
    w = g * a
    out = {}
    ridx = {c: i for i, c in enumerate(np.flatnonzero(REFER))}
    for c, name in enumerate(CH):
        auto = W["booked"] & (W["band"] == 2) & (W["ch"] == c)
        num, den = (w * W["bad"])[auto].sum(), w[auto].sum()
        if denom == "full":
            den = (a - (1.0 - g) * W["bad"])[auto].sum()
        elif denom == "both":                           # and out of the defaults at full weight as well
            num = ((a - (1.0 - g)) * W["bad"])[auto].sum()
            den = (a - (1.0 - g) * W["bad"])[auto].sum()
        if REFER[c]:
            wr = w[W["isref"] & W["rec_pass"] & (W["ch"] == c)].sum()
            num, den = num + wr * bref[ridx[c]], den + wr
        out[name] = 100.0 * num / den
    return out


class Core(object):
    def __init__(self, W):
        self.W = W
        self.cache = {}
        self.dfit = {}

    def a(self, mode, **kw):
        key = ("a", mode, tuple(sorted(kw.items())))
        if key not in self.cache:
            W = self.W
            if mode == "gold":
                fk = (kw.get("shrink", True), kw.get("pass_only", False), kw.get("chain", False),
                      kw.get("trim", False))
                if fk not in self.dfit:
                    self.dfit[fk] = fit_delta(W, *fk)
                d, sig = self.dfit[fk][:2]
                self.cache[key] = afford_weight(W, "gold", d=d, sig=sig, hard=kw.get("hard", False),
                                                sig_scale=kw.get("sig_scale", 1.0))
            elif mode == "groupby":                     # each introducer's pairs read raw, the second as truth
                J = W["nsrc"]
                tot = np.bincount(W["pa"], weights=W["gap"], minlength=J)
                cnt = np.bincount(W["pa"], minlength=J)
                d = np.where(cnt > 0, tot / np.maximum(cnt, 1), 0.0)
                d[:2] = 0.0
                self.cache[key] = afford_weight(W, "gold", d=d, sig=1.0, hard=True)
            elif mode == "ratio":                       # each introducer's recorded ratios against the hub's and
                J = W["nsrc"]                           # the branches' own, the gap read as its convention
                lr = np.log(W["dti_rec"])
                m = ~W["fraud"] if kw.get("clean", False) else np.ones(W["n"], bool)
                if kw.get("booked", False):
                    m = m & W["booked"]
                cnt = np.bincount(W["src"][m], minlength=J)
                mean = np.bincount(W["src"][m], weights=lr[m], minlength=J) / np.maximum(cnt, 1)
                ref = float(lr[m & ~W["intro"]].mean())
                d = np.where(cnt > 0, ref - mean, 0.0)
                d[:2] = 0.0
                if kw.get("anchor") == "hub":           # re-centred type by type on the hub-checked pairs
                    hubp = W["pb"] == SRC_HUB
                    for lo, hi in W["types"]:
                        q = hubp & (W["pa"] >= lo) & (W["pa"] < hi)
                        pc = np.bincount(W["pa"][q], minlength=J)[lo:hi]
                        d[lo:hi] += W["gap"][q].mean() - (pc * d[lo:hi]).sum() / pc.sum()
                elif kw.get("anchor") == "pairs":       # calibrated on every pair: the pair's gap regressed on the
                    tp = np.zeros(J, int)               # two sources' ratio gaps, a level for each type
                    for k, (lo, hi) in enumerate(W["types"]):
                        tp[lo:hi] = k + 1
                    X = np.zeros((len(W["gap"]), 5))
                    X[:, 0] = d[W["pa"]] - d[W["pb"]]
                    for k in range(1, 5):
                        X[:, k] = (tp[W["pa"]] == k).astype(float) - (tp[W["pb"]] == k).astype(float)
                    beta = np.linalg.lstsq(X, W["gap"], rcond=None)[0]
                    d = beta[0] * d + np.concatenate([[0.0], beta[1:]])[tp]
                    d[:2] = 0.0
                self.cache[key] = afford_weight(W, "gold", d=d, sig=1.0, hard=True)
            elif mode == "cal":                         # the hub-checked pairs alone: by introducer where it has
                J = W["nsrc"]                           # eight or more of them, else its type's mean
                hubp = W["pb"] == SRC_HUB
                tot = np.bincount(W["pa"][hubp], weights=W["gap"][hubp], minlength=J)
                cnt = np.bincount(W["pa"][hubp], minlength=J)
                d = np.zeros(J)
                for lo, hi in W["types"]:
                    tm = tot[lo:hi].sum() / max(cnt[lo:hi].sum(), 1)
                    d[lo:hi] = np.where(cnt[lo:hi] >= kw.get("min_pairs", 8),
                                        tot[lo:hi] / np.maximum(cnt[lo:hi], 1), tm)
                self.cache[key] = afford_weight(W, "gold", d=d, sig=1.0, hard=True)
            elif mode == "flat":                        # one factor: introducer against hub, pairs read raw
                m = W["pb"] == SRC_HUB
                self.cache[key] = afford_weight(W, "flat", flat=float(W["gap"][m].mean()))
            elif mode == "haircut":                     # one haircut from the hub-checked pairs, for every
                J = W["nsrc"]                           # introducer or for each type: all of them or those whose
                q = W["pb"] == SRC_HUB                  # first reading passed, the mean gap or the median
                if kw.get("passed", False):
                    q = q & W["pfirst"]
                stat = np.median if kw.get("stat") == "median" else np.mean
                d = np.zeros(J)
                for lo, hi in W["types"]:
                    qq = q & (W["pa"] >= lo) & (W["pa"] < hi) if kw.get("by_type", False) else q
                    d[lo:hi] = float(stat(W["gap"][qq]))
                self.cache[key] = afford_weight(W, "gold", d=d, sig=1.0, hard=True)
            elif mode == "over":                        # every introducer at the top convention of its type
                d = self.dfit.setdefault((True, False, False, False), fit_delta(W))[0].copy()
                for lo, hi in W["types"]:
                    d[lo:hi] = d[lo:hi].max()
                self.cache[key] = afford_weight(W, "gold", d=d, sig=1.0, hard=True)
            elif mode == "cut":
                self.cache[key] = afford_weight(W, "cut", cut=kw.get("cut", 0.40))
            else:
                self.cache[key] = afford_weight(W, "lost")
        return self.cache[key]

    def g(self, mode, s3=("gold", {}), **kw):
        akey = (s3[0], tuple(sorted(s3[1].items()))) if mode == "gold" else None
        key = ("g", mode, akey, tuple(sorted(kw.items())))
        if key not in self.cache:
            self.cache[key] = fraud_weight(self.W, mode, a=self.a(s3[0], **s3[1]) if mode == "gold" else None,
                                           **kw)
        return self.cache[key]

    def figures(self, s1=("gold", {}), s2=("gold", {}), s3=("gold", {})):
        post = s3[0] == "gold" and s3[1].get("post", False)
        if post:
            s3 = ("gold", {k: v for k, v in s3[1].items() if k != "post"})
        denom = s2[1].get("denom", "chance")
        s2 = (s2[0], {k: v for k, v in s2[1].items() if k != "denom"})
        g = self.g(s2[0], s3=s3, **s2[1])
        a = self.a(s3[0], **s3[1])
        if post:                                    # the chance of passing, given the outcome too
            fk = (s3[1].get("shrink", True), s3[1].get("pass_only", False), s3[1].get("chain", False),
                  s3[1].get("trim", False))
            d, sig = self.dfit[fk][:2]
            a = afford_post(self.W, g, a, d, sig * s3[1].get("sig_scale", 1.0))
        bref = refer_rate(self.W, g * a, s1[0], **s1[1])
        return assemble(self.W, g, a, bref, denom=denom)


def truth(W):
    out = {}
    for c, name in enumerate(CH):
        m = (~W["fraud"]) & W["rec_pass"] & W["true_pass"] & ((W["band"] == 2) | W["isref"]) & (W["ch"] == c)
        out[name] = 100.0 * W["ystar"][m].mean()
    return out


# ------------------------------------------------------------------------------------------ the falsification check
def falsification(W, core):
    """Three statistics of the members' own records, each on a random half the model was not fitted on, in
    standard errors: the two books' defaults per referral, lenient underwriters less strict ones, at the fitted
    ratio (zero if the ratio is right); the share of the online defaults with four or more payments made; and
    the income gap, same customer, between the brokers the other half ranks highest and lowest. The check's
    figure is the sum of the three squared (a chi-square on three degrees of freedom)."""
    hA, hB = W["half"], ~W["half"]
    g = core.g("gold")
    a = core.a("gold")
    w = g * a
    # part 1: on the other half, the two books' total per referral, lenient half of underwriters less strict
    # half inside each channel and hub, at the ratio fitted on this half; in standard errors
    _, fa = fit_refer(W, w, mask=hA)
    Eb, Ab, Nb, Kb, Mdb, Mb = refer_tables(W, w, hB)
    hub = W["uwhub"]
    p = fa["p"]

    def contrast(kind):
        num = var = 0.0
        for h in (0, 1):
            idx = np.flatnonzero(hub == h)
            order = idx[np.argsort(p[idx])]
            k = len(order) // 2
            for c in range(4):
                r_ = {"fit": fa["r"][(c, h)], "raw": 1.0, "arr": 1.0, "flat": 0.0}[kind]
                Mx = Mdb if kind == "raw" else Mb     # raw: the starter loans' own defaults, as recorded
                t, v = [], []
                for grp in (order[-k:], order[:k]):
                    e, a_, n_ = Eb[grp, c].sum(), Ab[grp, c].sum(), Nb[grp, c].sum()
                    m_ = (Mx[grp, c] / fa["phi"][grp, c]).sum()
                    m2 = (Mx[grp, c] / fa["phi"][grp, c] ** 2).sum()
                    if kind == "flat":          # the approved loans' rate, the same whoever approved
                        t.append(n_ / a_)
                        v.append(n_ / a_ ** 2)
                    else:
                        t.append((n_ + r_ * m_) / e)
                        v.append((n_ + r_ ** 2 * m2) / e ** 2)
                wt = 1.0 / (v[0] + v[1])
                num += wt * (t[0] - t[1])
                var += wt
        # the fitted ratio carries its own sampling error from an equal half, so its variance is doubled
        return abs(num) / np.sqrt(var) / (np.sqrt(2.0) if kind == "fit" else 1.0)
    e1 = {"fit": contrast("fit"), "flat": contrast("flat"), "raw": contrast("raw"), "arr": contrast("arr")}
    # part 2
    _, fm = fit_fraud(W, a=a, mask=hA)
    on = W["bad"] & hB & (W["ch"] == 1)
    late = W["t"] >= 4
    obs2 = late[on].mean()
    se2 = np.sqrt(obs2 * (1 - obs2) / on.sum())
    cell, sb = fm["cell"], W["sband"]
    cl, fl = fm["C"][:, 4:].sum(axis=1), fm["Fh"][4:].sum()
    pi = fm["pi"][cell[on]]
    p_fit = (pi * fl + (1 - pi) * cl[sb[on]]).mean()
    conf = W["confirmed"][on]
    fl_c = late[W["bad"] & W["confirmed"] & hA].mean()
    p_flag = (conf * fl_c + (~conf) * cl[sb[on]]).mean()
    early = W["t"][on] <= 1
    cl2 = fm["C"][:, 4:].sum(axis=1) / fm["C"][:, 2:].sum(axis=1)
    p_cut = ((~early) * cl2[sb[on]]).mean()
    e2 = {"fit": abs(p_fit - obs2) / se2, "flag": abs(p_flag - obs2) / se2, "cut": abs(p_cut - obs2) / se2}
    # part 3
    d, _, s2, deg = fit_delta(W, pmask=W["phalf"])
    hubp = W["pb"] == SRC_HUB
    lo_b, hi_b = W["types"][0]
    idx = np.arange(lo_b, hi_b)
    idx = idx[deg[idx] >= 30]
    order = idx[np.argsort(d[idx])]
    third = len(order) // 3
    low, high = order[:third], order[-third:]
    feeds = np.arange(*W["types"][1])
    mB = ~W["phalf"] & np.isin(W["pb"], feeds)          # the brokers' customers next evidenced through a feed
    mh, ml = mB & np.isin(W["pa"], high), mB & np.isin(W["pa"], low)
    obs3 = W["gap"][mh].mean() - W["gap"][ml].mean()
    se3 = np.sqrt(s2 / mh.sum() + s2 / ml.sum())
    vfit = 0.0                                           # the fitted conventions' own error in the prediction
    for m_ in (mh, ml):
        cnt = np.bincount(W["pa"][m_], minlength=len(d)).astype(float)
        vfit += float(((cnt / cnt.sum()) ** 2 * s2 / np.maximum(deg, 1.0)).sum())
    se3f = np.sqrt(se3 ** 2 + vfit)
    p3 = (d[W["pa"][mh]] - d[W["pb"][mh]]).mean() - (d[W["pa"][ml]] - d[W["pb"][ml]]).mean()
    tb_ = float(W["gap"][hubp & W["phalf"] & (W["pa"] >= lo_b) & (W["pa"] < hi_b)].mean())
    e3 = {"fit": abs(p3 - obs3) / se3f, "face": abs(obs3) / se3, "flat": abs(obs3) / se3, "tb": tb_}
    tot = lambda k1, k2, k3: float(e1[k1] ** 2 + e2[k2] ** 2 + e3[k3] ** 2)  # noqa: E731
    return dict(golden=tot("fit", "fit", "fit"),
                rivals={"S1 lost (the approved loans' rate for everyone referred)": tot("flat", "fit", "fit"),
                        "S1 raw (the declined at their starter-loan rate)": tot("raw", "fit", "fit"),
                        "S1 over (the declined at their starter loans' arrears rate)": tot("arr", "fit", "fit"),
                        "S2 lost (confirmed fraud only)": tot("fit", "flag", "fit"),
                        "S2 cut (two payments or fewer is fraud)": tot("fit", "cut", "fit"),
                        "S3 lost (income at face value)": tot("fit", "fit", "face"),
                        "S3 flat (one haircut from the hub-checked pairs)": tot("fit", "fit", "flat"),
                        "direct": tot("flat", "flag", "face"),
                        "rigorous": tot("raw", "flag", "face")},
                parts=(e1, e2, e3))


# ------------------------------------------------------------------------- the rebuilds the battery leaves out
def closures(W, core):
    """Each rebuild of an estimator that the battery leaves out, with the figure from the members' own records
    that rules on it. Arithmetic on the records; nothing here is fitted to an outcome the answer uses."""
    a, g = core.a("gold"), core.g("gold")
    w = g * a
    bad, ch, conf, kg = W["bad"], W["ch"], W["confirmed"], W["kg"]
    part = [c for c in range(len(CH)) if CH[c] in ("comparison", "motor", "retail")]
    out = {}
    # 1. the population the fraud share is fitted on: the confirmed frauds' chance of passing on the hub's basis
    #    against the other defaults', and the mixture's share on the accounts weighted by the chance of passing
    #    against the same mixture on the accounts weighted by the chance of failing
    gk, gd = fit_fraud(W, a=a)[0], fit_fraud(W, a=1.0 - a)[0]
    pop = {}
    for c in part:
        m1, m0, m = bad & conf & (ch == c), bad & ~conf & (ch == c), bad & (ch == c)
        z = (a[m1].mean() - a[m0].mean()) / np.sqrt(a[m1].var() / m1.sum() + a[m0].var() / m0.sum())
        pop[CH[c]] = dict(conf=float(a[m1].mean()), other=float(a[m0].mean()), z=float(z),
                          kept=float((a[m] * (1 - gk[m])).sum() / a[m].sum()),
                          dropped=float(((1 - a[m]) * (1 - gd[m])).sum() / (1 - a[m]).sum()))
    out["population"] = pop
    out["one share for kept and dropped"] = core.figures(s2=("gold", {"weights": "all"}))
    out["a share for each of two bands of the chance of passing"] = core.figures(s2=("gold", {"weights": "all",
                                                                                             "groups": 2}))
    # 2. the population the ratio is fitted on: the referrals the test keeps against all of them as recorded
    hub = W["uwhub"]

    def jack(wt, cs=range(4)):
        E, A, N, K, Md, Ma = refer_tables(W, wt)
        phi = np.tile(K.sum(axis=0) / np.maximum((E - A).sum(axis=0), 1e-9), (len(hub), 1))
        Cp = Ma / np.maximum(phi, 1e-9)
        p = A.sum(axis=1) / np.maximum(E.sum(axis=1), 1e-9)

        def ratio(drop=-1):
            num = den = 0.0
            for h in (0, 1):
                idx = np.flatnonzero((hub == h) & (np.arange(len(hub)) != drop))
                for c in cs:
                    e = E[idx, c]
                    pm = (e * p[idx]).sum() / e.sum()
                    num += ((p[idx] - pm) * N[idx, c]).sum()
                    den -= ((p[idx] - pm) * Cp[idx, c]).sum()
            return num / den
        return ratio(), np.array([ratio(i) for i in range(len(hub))])

    def jse(j):
        return float(np.sqrt((len(j) - 1.0) / len(j) * ((j - j.mean()) ** 2).sum()))
    rk, jk = jack(w)
    rr, jr = jack(1.0 - conf)
    rkp, jkp = jack(w, cs=(1, 2, 3))
    rd, jd = jack((1.0 - a) * (1.0 - conf), cs=(1, 2, 3))
    dec = W["cb"] & W["isref"] & W["rec_pass"] & np.isin(ch, part)
    out["ratio"] = dict(kept=float(rk), se=jse(jk), recorded=float(rr), diff=float(rr - rk), diff_se=jse(jr - jk),
                        z=float((rr - rk) / jse(jr - jk)), partner_kept=float(rkp), partner_dropped=float(rd),
                        partner_z=float((rd - rkp) / jse(jd - jkp)),
                        arrears_kept=float((a * W["cb_arr"])[dec].sum() / a[dec].sum()),
                        arrears_dropped=float(((1 - a) * W["cb_arr"])[dec].sum() / (1 - a)[dec].sum()))
    out["ratio fitted on the referrals as recorded"] = core.figures(s1=("gold", {"rw": "recorded"}))
    out["the same, approval share from a random half"] = core.figures(s1=("gold", {"rw": "recorded", "split": "iv"}))
    # 3. one fraud share for a whole channel: the likelihood ratio against a share for each linked class and band
    _, fm = fit_fraud(W, a=a)
    lr = {}
    for c in [1] + part:
        cells = fm["cch"] == c
        lr[CH[c]] = float(2.0 * (fm["ll"][:, cells].max(axis=0).sum() - fm["ll"][:, cells].sum(axis=1).max()))
    out["linked classes"] = dict(lr=lr, df=11)
    out["one fraud share for a whole channel"] = core.figures(s2=("gold", {"one_share": True}))
    # 4. the frauds taken out of the defaults and the accounts at full weight: the accounts left with a weight
    #    under zero
    neg = bad & (a - (1.0 - g) < 0.0) & np.isin(ch, part)
    out["negative"] = dict(n=int(neg.sum()), of=int((bad & np.isin(ch, part)).sum()))
    out["frauds out of the defaults and the accounts at full weight"] = core.figures(s2=("gold", {"denom": "both"}))
    # 5. the starter take-up: one for every channel, or one for each underwriter
    E, A, N, K, Md, Ma = refer_tables(W, w)
    D = E - A
    tu0 = K.sum() / D.sum()
    tuc = K.sum(axis=0) / D.sum(axis=0)
    out["take-up"] = dict(by_channel=[float(x) for x in tuc],
                          chi_channels=float(((K.sum(axis=0) - D.sum(axis=0) * tu0) ** 2
                                              / (D.sum(axis=0) * tu0 * (1 - tu0))).sum()),
                          chi_underwriters=float(((K - D * tuc[None, :]) ** 2
                                                  / np.maximum(D * tuc[None, :] * (1 - tuc[None, :]), 1e-9)).sum()),
                          df_underwriters=int(K.size - K.shape[1]))
    out["one take-up for every channel"] = core.figures(s1=("gold", {"phi_by": "pooled"}))
    out["a take-up for each underwriter"] = core.figures(s1=("gold", {"phi_by": "uw"}))
    # 6. the starter book's two outcomes as the ratio's marker: the standard defaults per referral regressed on
    #    both markers per referral across underwriters, inside channel and hub, weighted by referrals; and each
    #    marker's ratio with its own jackknife error. The default flag's central fit is in the battery.
    phi = np.tile(tuc, (len(hub), 1))
    cols, wts = [], []
    for c in range(4):
        for h in (0, 1):
            j = hub == h
            wt = E[j, c]
            cols.append([v[j, c] - (wt * v[j, c]).sum() / wt.sum()
                         for v in (N / E, (Ma / phi) / E, (Md / phi) / E)])
            wts.append(wt)
    y = np.concatenate([c_[0] for c_ in cols])
    X = np.column_stack([np.concatenate([c_[1] for c_ in cols]), np.concatenate([c_[2] for c_ in cols])])
    wt = np.concatenate(wts)
    xtw = X.T * wt
    b = np.linalg.solve(xtw @ X, xtw @ y)
    res = y - X @ b
    cov = (wt * res ** 2).sum() / (len(y) - 2 - 8) * np.linalg.inv(xtw @ X)
    mk = dict(arrears=float(b[0]), arrears_se=float(np.sqrt(cov[0, 0])), default=float(b[1]),
              default_se=float(np.sqrt(cov[1, 1])))
    for oc in ("arrears", "default"):
        _, fs = fit_refer(W, w, r_by="shrunk", outcome=oc)
        mk[oc + "_rel"] = float(fs["se0"] / fit_refer(W, w, outcome=oc)[1]["r"][(0, 0)])
    out["marker"] = mk
    out["the default flag as the marker"] = core.figures(s1=("gold", {"outcome": "default"}))
    out["the default flag, its ratio two of its own standard errors down"] = core.figures(
        s1=("gold", {"outcome": "default", "r_se": -2.0}))
    # 7. the refused rebuilds taken together: one fraud share for kept and dropped, the frauds out of the accounts
    #    at full weight, the ratio on the referrals as recorded with the approval share from a random half
    rec = ("gold", {"rw": "recorded", "split": "iv"})
    out["refused together"] = core.figures(s1=rec, s2=("gold", {"weights": "all", "denom": "full"}))
    out["refused together, coarse bins"] = core.figures(s1=rec, s2=("gold", {"weights": "all", "denom": "full",
                                                                               "bins": BINS3}))
    return out


def print_closures(cz):
    """The closures as printed lines, the form the note and the answer blocks cite."""
    def six(f):
        return ", ".join("%s %.3f" % (m, f[m]) for m in CH)
    print("REBUILDS THE BATTERY LEAVES OUT, and the figure from the records that rules on each")
    for m, v in cz["population"].items():
        print("  fraud share, %-10s confirmed frauds pass on the hub's basis with chance %.3f, the other defaults "
              "%.3f (z %.1f); the mixture's share among the defaults weighted by the chance of passing %.3f, by "
              "the chance of failing %.3f" % (m + ":", v["conf"], v["other"], v["z"], v["kept"], v["dropped"]))
    print("  so one share for kept and dropped is refused: %s" % six(cz["one share for kept and dropped"]))
    print("  and a share for each of two bands of the chance of passing, every booked default at full weight, "
          "lands with the golden: %s" % six(cz["a share for each of two bands of the chance of passing"]))
    r = cz["ratio"]
    print("  ratio: %.4f on the referrals weighted as the 2027 book (jackknife se %.4f), %.4f on the referrals as "
          "recorded; difference %.4f, its jackknife se %.4f, z %.2f; partner channels kept %.3f, dropped %.3f "
          "(z %.2f); starter loans ever two instalments behind: %.3f of the kept, %.3f of the dropped" % (
              r["kept"], r["se"], r["recorded"], r["diff"], r["diff_se"], r["z"], r["partner_kept"],
              r["partner_dropped"], r["partner_z"], r["arrears_kept"], r["arrears_dropped"]))
    print("  so the ratio fitted on the referrals as recorded is refused (it holds every call): %s; with the "
          "approval share from a random half: %s" % (six(cz["ratio fitted on the referrals as recorded"]),
                                                     six(cz["the same, approval share from a random half"])))
    l = cz["linked classes"]
    print("  one fraud share for a whole channel: likelihood ratio against a share for each linked class and score "
          "band %s on %d degrees of freedom; refused: %s" % (
              ", ".join("%s %.0f" % (m, v) for m, v in l["lr"].items()), l["df"],
              six(cz["one fraud share for a whole channel"])))
    n = cz["negative"]
    print("  frauds out of the defaults and the accounts at full weight: %d of the partner channels' %d defaults "
          "(%.1f per cent) are left with a weight under zero; refused: %s" % (
              n["n"], n["of"], 100.0 * n["n"] / n["of"],
              six(cz["frauds out of the defaults and the accounts at full weight"])))
    t = cz["take-up"]
    print("  starter take-up by channel %s: chi-square against one take-up %.0f on 3 degrees of freedom; across "
          "underwriters inside a channel %.0f on %d; one take-up for every channel is refused: %s; one for each "
          "underwriter over the channels together is refused: %s" % (
              ", ".join("%.3f" % x for x in t["by_channel"]), t["chi_channels"], t["chi_underwriters"],
              t["df_underwriters"], six(cz["one take-up for every channel"]),
              six(cz["a take-up for each underwriter"])))
    k = cz["marker"]
    print("  the starter default flag as the ratio's marker: fitted beside the arrears marker across underwriters "
          "its coefficient is %.3f (se %.3f) against %.3f (se %.3f); its ratio's jackknife error is %.1f per cent "
          "against %.1f; its central fit is in the battery (%s); its ratio two of its own standard errors down "
          "is not the golden's forcing (%s)" % (
              k["default"], k["default_se"], k["arrears"], k["arrears_se"], 100 * k["default_rel"],
              100 * k["arrears_rel"], six(cz["the default flag as the marker"]),
              six(cz["the default flag, its ratio two of its own standard errors down"])))
    print("  the refused rebuilds taken together (one fraud share for kept and dropped, the frauds out of the accounts "
          "at full weight, the ratio on the referrals as recorded with the approval share from a random half) hold "
          "every call: %s; with the payment counts in three bins as well: %s" % (
              six(cz["refused together"]), six(cz["refused together, coarse bins"])))


# ------------------------------------------------------------------------------------------- the variant battery
BINS3 = (0, 1, 2, 2, 2, 2, 2)                       # payments made before default: none, one, two or more
BINS2 = (0, 0, 1, 1, 1, 1, 1)                       # fewer than two, two or more
SPEC4 = {"lk2": True, "conf_one": False, "screen": 0.0, "f_conf": True}


def battery_settings():
    """The rebuilds of the three estimators' conventions: sixteen of the two-book fit (the split, the pooling,
    the take-up grain, the starter outcome, the approval share from a random half, the ratio two of its own
    standard errors either way), twenty-two of the mixture and the assembly (the anchor, the payment bins, the
    score bands, the linked classes, the profile's cases, the screen, the confirmed cases, the frauds out of the
    accounts at full weight, the share fitted on every booked default with the chance of passing as a cell, and
    two stacks of switches that pull the same way) and eight of the convention fit, crossed one at a time and
    on a quarter of the full cross."""
    v1 = [{}, {"split": "tercile"}, {"split": "half"}, {"r_by": "hub"}, {"r_by": "shrunk"}, {"phi_by": "hub"},
          {"outcome": "default"}, {"outcome": "default", "split": "half"}, {"outcome": "default", "split": "tercile"},
          {"outcome": "default", "r_by": "shrunk"}, {"r_by": "hub", "split": "half"},
          {"split": "iv"}, {"phi_by": "uwch"}, {"r_se": 2.0}, {"r_se": -2.0}, {"split": "iv", "phi_by": "uwch"}]
    v2 = [{}, {"anchor": (0,)}, {"anchor": (2,)}, {"merged": True}, {"pooled": True}, {"f_conf": True},
          {"upper": True}, {"screen": 6.63},
          {"bins": BINS3}, {"bins": BINS2}, {"lk2": True}, {"conf_one": False}, {"screen": 0.0},
          {"anchor_kgmax": 2}, dict(SPEC4), dict(SPEC4, bins=BINS3), {"denom": "full"},
          {"weights": "all", "groups": 2}, {"weights": "all", "groups": 5}, {"groups": 4},
          {"anchor": (0,), "pooled": True, "upper": True, "lk2": True}, {"bins": BINS2, "anchor": (2,)}]
    v3 = [{}, {"shrink": False}, {"hard": True}, {"chain": True}, {"pass_only": True}, {"sig_scale": 1.4},
          {"trim": True}, {"post": True}]
    out = []
    for i, a1 in enumerate(v1):
        for j, a2 in enumerate(v2):
            for k, a3 in enumerate(v3):
                if (i + j + k) % 4 == 0 or (i, j, k) == (0, 0, 0) or (i == 0) + (j == 0) + (k == 0) == 2:
                    out.append((a1, a2, a3))
    return out


# ------------------------------------------------------------------------------------------------------- the spec
def stack_settings():
    """The battery's own switches stacked, as (two-book, mixture, convention) settings: the ratio as fitted, from a
    random half and two standard errors either way, by the take-up of the channel and of the underwriter in the
    channel, by the seven payment bins and the two coarse ones, by the mixture as specified and with its four
    switches thrown together. 48 rebuilds."""
    out = []
    for a1 in ({}, {"split": "iv"}, {"r_se": 2.0}, {"r_se": -2.0}):
        for tu in ({}, {"phi_by": "uwch"}):
            for bn in ({}, {"bins": BINS3}, {"bins": BINS2}):
                for sp in ({}, SPEC4):
                    out.append((dict(a1, **tu), dict(bn, **sp), {}))
    return out


def corner_settings():
    """Every switch of all three estimators pushed one way at once, as (label, two-book, mixture, convention)
    settings; found by searching the full cross of the mixture's switches against the furthest two-book and
    convention settings, member by member."""
    up2 = {"anchor": (2,), "f_conf": True, "denom": "full", "pooled": True, "groups": 4, "bins": BINS2}
    dn2 = {"anchor": (0,), "groups": 4, "bins": BINS2, "lk2": True}
    dn3 = {"chain": True, "sig_scale": 1.4, "post": True}
    return [
        ("every switch up, the lenient-half ratio and the underwriter's own take-up",
         {"split": "half", "phi_by": "uwch"}, up2, {"sig_scale": 1.4}),
        ("every switch up, the golden's ratio two standard errors up",
         {"r_se": 2.0, "phi_by": "uwch"}, up2, {"sig_scale": 1.4}),
        ("every switch up, the lenient-half ratio two of its own standard errors up",
         {"r_se": 2.0, "split": "half"}, up2, {"sig_scale": 1.4}),
        ("every switch down, the golden's ratio two standard errors down", {"r_se": -2.0}, dn2, dn3),
        ("online's highest: fewer than two payments against two or more, the broker anchor, the confirmed profile",
         {}, {"bins": BINS2, "anchor": (2,), "f_conf": True, "anchor_kgmax": 2}, {}),
        ("online's lowest: the branch anchor, one credit profile, the upper score bands and the linked classes pooled",
         {}, {"anchor": (0,), "pooled": True, "upper": True, "lk2": True}, {}),
    ]


def main():
    W = build_world()
    core = Core(W)
    G = ("gold", {})
    LOST = {"S1": ("lost", {}), "S2": ("lost", {}), "S3": ("lost", {})}

    def lat(lost):
        return core.figures(s1=LOST["S1"] if "S1" in lost else G, s2=LOST["S2"] if "S2" in lost else G,
                            s3=LOST["S3"] if "S3" in lost else G)

    tr = truth(W)
    gold = core.figures()
    lattice = {}
    for k in ("S1", "S2", "S3", "S1+S2", "S1+S3", "S2+S3", "S1+S2+S3"):
        lattice[k] = lat(k.split("+"))

    # the variant battery: every convention of the three estimators, rebuilt
    battery = [core.figures(s1=("gold", a1), s2=("gold", a2), s3=("gold", a3)) for a1, a2, a3 in battery_settings()]

    direct = core.figures(s1=("lost", {}), s2=("raw", {}), s3=("lost", {}))
    rigorous = core.figures(s1=("raw", {}), s2=("lost", {}), s3=("lost", {}))
    run_routes = {
        "generous": core.figures(s1=("over", {}), s2=("over", {}), s3=("over", {})),
        "calibrated": core.figures(s1=("cal", {}), s2=("cal", {}), s3=("cal", {})),
        "hedge": lattice["S1+S2+S3"],
        "cutoff": core.figures(s1=("short", {}), s2=("cut", {"tcut": 1}), s3=("cut", {"cut": 0.40})),
    }
    for t in (0, 2, 3, 4):
        run_routes["cutoff:payments<=%d" % t] = core.figures(s1=("short", {}), s2=("cut", {"tcut": t}),
                                                             s3=("cut", {"cut": 0.40}))
    for ln in (0.70, 0.85):
        run_routes["cutoff:lenient>=%.2f" % ln] = core.figures(s1=("short", {"lenient": ln}),
                                                               s2=("cut", {"tcut": 1}), s3=("cut", {"cut": 0.40}))
    for c in (0.36, 0.43):
        run_routes["cutoff:dti>=%.2f" % c] = core.figures(s1=("short", {}), s2=("cut", {"tcut": 1}),
                                                          s3=("cut", {"cut": c}))
    run_routes["calibrated:starter book only"] = core.figures(s1=("cal", {}), s2=("lost", {}), s3=("lost", {}))
    run_routes["generous:starter book as recorded"] = core.figures(s1=("raw", {}), s2=("over", {}), s3=("over", {}))
    run_routes["calibrated:investigations only"] = core.figures(s1=("lost", {}), s2=("cal", {}), s3=("lost", {}))
    run_routes["calibrated:hub-checked pairs only"] = core.figures(s1=("lost", {}), s2=("lost", {}), s3=("cal", {}))
    run_routes["calibrated:one haircut"] = core.figures(s1=("cal", {}), s2=("cal", {}), s3=("flat", {}))
    run_routes["calibrated:introducer ratios against the direct channels', levelled on the hub-checked pairs"] = \
        core.figures(s1=("cal", {}), s2=("cal", {}), s3=("ratio", {"anchor": "hub"}))
    run_routes["calibrated:introducer ratios against the direct channels', calibrated on every pair"] = \
        core.figures(s1=("cal", {}), s2=("cal", {}), s3=("ratio", {"anchor": "pairs"}))
    run_routes["generous:introducer ratios against the direct channels'"] = \
        core.figures(s1=("over", {}), s2=("over", {}), s3=("ratio", {}))

    over = {"S1": core.figures(s1=("over", {})), "S2": core.figures(s2=("over", {})),
            "S3": core.figures(s3=("over", {}))}
    for k_ in (3, 6, 12):
        for fill, lab in (("none", "approvals only"), ("default", "declines at the starter default rate"),
                          ("arrears", "declines at the starter arrears rate")):
            run_routes["cutoff:%d most lenient underwriters, %s" % (k_, lab)] = core.figures(
                s1=("lenient", {"k": k_, "fill": fill}))
    run_routes["calibrated:standard book carried to everyone approved, quadratic"] = core.figures(s1=("extrap", {}))
    run_routes["calibrated:standard book carried to everyone approved, linear"] = core.figures(
        s1=("extrap", {"form": "lin"}))
    run_routes["hedge:halfway between the starter default and arrears readings"] = core.figures(s1=("mid", {}))
    run_routes["calibrated:starter rate scaled by the two books' rates"] = core.figures(s1=("cal", {}))
    short = {"S1": core.figures(s1=("lenient", {"k": 6, "fill": "default"})),
             "S2": core.figures(s2=("cut", {"tcut": 0})),
             "S3": min((core.figures(s3=("groupby", {})), core.figures(s3=("ratio", {}))),
                       key=lambda f: abs(f["broker"] - gold["broker"]))}    # the nearer of the two group-bys
    opens = {"S1": "branch", "S2": "online", "S3": "broker"}
    fz = falsification(W, core)

    # the rebuilds the battery leaves out, each with the figure that rules on it, and the battery's own switches
    # stacked: the ratio as fitted, from a random half and two standard errors either way, by the seven payment
    # bins and the two coarse ones, by the take-up of the channel and of the underwriter in the channel, by the
    # mixture as specified and with its four switches thrown together
    cz = closures(W, core)
    print_closures(cz)
    stack = [core.figures(s1=("gold", a1), s2=("gold", a2), s3=("gold", a3)) for a1, a2, a3 in stack_settings()]

    def klass(x, m):
        return sum(1 for l in LINES[m] if x >= l)
    print("THE BATTERY'S SWITCHES STACKED (%d rebuilds): %s; calls moved %d; nearest to a line %s" % (
        len(stack), "; ".join("%s %.3f to %.3f" % (m, min(f[m] for f in stack), max(f[m] for f in stack))
                              for m in CH),
        sum(1 for f in stack for m in CH if klass(f[m], m) != klass(gold[m], m)),
        "%s %.3f" % min(((m, min(abs(f[m] - l) for f in stack for l in LINES[m])) for m in CH), key=lambda t: t[1])))
    fam_near = min(((m, min(abs(b[m] - l) for b in battery for l in LINES[m])) for m in CH), key=lambda t: t[1])
    print("THE BATTERY (%d rebuilds): nearest figure to a line %s %.3f" % (len(battery), fam_near[0], fam_near[1]))
    corners = [(lab, core.figures(s1=("gold", a1), s2=("gold", a2), s3=("gold", a3)))
               for lab, a1, a2, a3 in corner_settings()]
    for lab, f in corners:
        print("CORNER %s: %s; calls moved %d" % (lab, ", ".join("%s %.3f" % (m, f[m]) for m in CH),
                                                 sum(1 for m in CH if klass(f[m], m) != klass(gold[m], m))))

    if DIAG:
        print("truth   ", {k: round(v, 3) for k, v in tr.items()})
        print("golden  ", {k: round(v, 3) for k, v in gold.items()})
        for k in sorted(lattice):
            print("%-9s" % k, {m: round(v, 3) for m, v in lattice[k].items()})
        for m in CH:
            fam = [b[m] for b in battery]
            print("family %-10s %.3f to %.3f (spread %.3f)" % (m, min(fam), max(fam), max(fam) - min(fam)))
            lo_, hi_ = min(fam + [gold[m]]), max(fam + [gold[m]])
            b0_, b1_ = lo_ - corelib.BAND_ROOM * (hi_ - lo_), hi_ + corelib.BAND_ROOM * (hi_ - lo_)
            print("band   %-10s %.3f to %.3f; a figure is earned from %.3f to %.3f; nearest family figure to a line "
                  "%.3f" % (m, b0_, b1_, gold[m] - corelib.NEAR_MISS * (gold[m] - b0_),
                            gold[m] + corelib.NEAR_MISS * (b1_ - gold[m]),
                            min(abs(x - l) for x in (lo_, hi_) for l in LINES[m])))
        print("direct  ", {k: round(v, 3) for k, v in direct.items()})
        print("rigorous", {k: round(v, 3) for k, v in rigorous.items()})
        for k in sorted(run_routes):
            print("%-70s" % k, {m: round(v, 2) for m, v in run_routes[k].items()})
        for s in over:
            print("over %s " % s, {m: round(v, 3) for m, v in over[s].items()})
            print("short %s" % s, {m: round(v, 3) for m, v in short[s].items()})
        print("falsification", round(fz["golden"], 2), {k: round(v, 1) for k, v in fz["rivals"].items()}, fz["parts"])
        d, sig, s2, deg = core.dfit[(True, False, False, False)]
        print("delta fit: corr %.3f, sig %.3f, pairs %d" % (np.corrcoef(d[2:], W["delta"][2:])[0, 1], sig,
                                                           len(W["gap"])))
        g, fm = fit_fraud(W, a=core.a("gold"))
        bk = W["booked"]
        for c, name in enumerate(CH):
            m = bk & (W["ch"] == c)
            print("fraud %-10s booked %6d true %.4f est %.4f confirmed %.4f bads %d" % (
                name, m.sum(), W["fraud"][m].mean(), 1 - g[m].mean(), W["confirmed"][m].mean(),
                (W["bad"] & m).sum()))
        for c, name in enumerate(CH):               # the reference book as recorded, and the world's sizes
            m = W["ch"] == c
            print("recorded %-10s applications %6d booked %6d refer band %6d fail the test as submitted %6d "
                  "recorded default rate, every default counted %.2f" % (
                      name, m.sum(), (m & W["booked"]).sum(), (m & (W["band"] == 1)).sum(),
                      (m & ~W["rec_pass"]).sum(), 100 * W["bad"][m & W["booked"]].mean()))
        rf = W["isref"] & W["rec_pass"]
        print("sizes: referrals decided by the hub %d, approved %d, declined %d, starter loans %d, starter "
              "defaults %d, starter accounts ever two behind %d, investigations %d, confirmed %d, standard-loan "
              "defaults %d, pairs %d, pairs with the hub second %d" % (
                  rf.sum(), (rf & W["approved"]).sum(), W["declined"].sum(), W["cb"].sum(), W["cb_bad"].sum(),
                  W["cb_arr"].sum(), W["investigated"].sum(), W["confirmed"].sum(), W["bad"].sum(),
                  len(W["gap"]), (W["pb"] == SRC_HUB).sum()))
        for (lo_, hi_), nm in zip(W["types"], ("broker", "feed", "dealer", "retailer")):   # the world's shape
            dd = W["delta"][lo_:hi_]
            print("conventions %-8s mean %.3f, under 0.07 %d, 0.07 to 0.25 %d, 0.25 or more %d of %d, top %.3f; "
                  "by 0.05 from zero %s" % (nm, dd.mean(), (dd < 0.07).sum(), ((dd >= 0.07) & (dd < 0.25)).sum(),
                                            (dd >= 0.25).sum(), len(dd), dd.max(),
                                            np.histogram(dd, bins=np.arange(0.0, 0.5001, 0.05))[0].tolist()))
        hubp_ = W["pb"] == SRC_HUB
        print("one haircut from the hub-checked pairs %.3f; brokers' hub-checked pairs %.3f" % (
            W["gap"][hubp_].mean(), W["gap"][hubp_ & (W["pa"] >= W["types"][0][0]) & (W["pa"] < W["types"][0][1])].mean()))
        print("hub-checked pairs: median gap %.3f; first readings that passed %d, their mean gap %.3f and median %.3f" % (
            np.median(W["gap"][hubp_]), int((hubp_ & W["pfirst"]).sum()), W["gap"][hubp_ & W["pfirst"]].mean(),
            np.median(W["gap"][hubp_ & W["pfirst"]])))
        lr_ = np.log(W["dti_rec"])
        print("mean recorded ratio: direct channels %.3f, broker %.3f, comparison feeds %.3f, dealer %.3f, retailer %.3f; "
              "application frauds booked %d" % tuple(
                  [float(np.exp(lr_[~W["intro"]].mean()))]
                  + [float(np.exp(lr_[(W["src"] >= lo_) & (W["src"] < hi_)].mean())) for lo_, hi_ in W["types"]]
                  + [int((W["fraud"] & W["booked"]).sum())]))
        dfit_ = core.dfit[(True, False, False, False)][0]
        J_ = W["nsrc"]
        cnt_ = np.bincount(W["src"], minlength=J_)
        rg_ = lr_[~W["intro"]].mean() - np.bincount(W["src"], weights=lr_, minlength=J_) / np.maximum(cnt_, 1)
        for (lo_, hi_), nm_ in zip(W["types"], ["broker", "feed", "dealer", "retailer"]):
            print("fitted conventions %-8s at 0.20 or more %d, under 0.10 %d of %d; root mean square error against "
                  "the world's: the web fit %.3f, the ratio gaps %.3f" % (
                      nm_, int((dfit_[lo_:hi_] >= 0.20).sum()), int((dfit_[lo_:hi_] < 0.10).sum()), hi_ - lo_,
                      np.sqrt(((dfit_[lo_:hi_] - W["delta"][lo_:hi_]) ** 2).mean()),
                      np.sqrt(((rg_[lo_:hi_] - W["delta"][lo_:hi_]) ** 2).mean())))
        rem = np.isin(W["ch"], [1, 3, 4, 5])
        whole = np.floor(W["score"]).astype(int)
        print("remote channels' applications by whole score 616 to 626 %s; application frauds on them %s" % (
            [int((whole[rem] == k).sum()) for k in range(616, 627)],
            [int((whole[W["fraud"]] == k).sum()) for k in range(616, 627)]))
        own = W["src"] < 2
        print("recorded ratio: smallest %.3f; hub and branch evidenced, by 0.01 from 0.03 to 0.12 %s" % (
            W["dti_rec"].min(), np.histogram(W["dti_rec"][own], bins=np.arange(0.03, 0.1201, 0.01))[0].tolist()))
        for lab, kw in (("S2 alone, payments<=1", dict(s2=("cut", {"tcut": 1}))),
                        ("S2 alone, payments<=2", dict(s2=("cut", {"tcut": 2}))),
                        ("S2 alone, payments<=3", dict(s2=("cut", {"tcut": 3}))),
                        ("S2 alone, investigations' confirmation rate carried", dict(s2=("cal", {}))),
                        ("fork: linked clusters of two to four as one class", dict(s2=("gold", {"kpool": True}))),
                        ("fork: starter take-up by channel and hub", dict(s1=("gold", {"phi_by": "hub"}))),
                        ("S3 alone, hub-checked pairs only", dict(s3=("cal", {}))),
                        ("S3 alone, each introducer's pairs read raw", dict(s3=("groupby", {}))),
                        ("S3 alone, introducer ratios against the direct channels'", dict(s3=("ratio", {}))),
                        ("S3 alone, the same on booked loans", dict(s3=("ratio", {"booked": True}))),
                        ("S3 alone, the same levelled on the hub-checked pairs", dict(s3=("ratio", {"anchor": "hub"}))),
                        ("S3 alone, the same calibrated on every pair", dict(s3=("ratio", {"anchor": "pairs"}))),
                        ("S3 alone, one haircut", dict(s3=("flat", {}))),
                        ("S3 alone, one haircut, the median gap", dict(s3=("haircut", {"stat": "median"}))),
                        ("S3 alone, one haircut, first readings that passed, mean", dict(s3=("haircut", {"passed": True}))),
                        ("S3 alone, one haircut, first readings that passed, median",
                         dict(s3=("haircut", {"passed": True, "stat": "median"}))),
                        ("S3 alone, a haircut for each type, mean", dict(s3=("haircut", {"by_type": True}))),
                        ("S3 alone, a haircut for each type, median",
                         dict(s3=("haircut", {"by_type": True, "stat": "median"}))),
                        ("S3 alone, a haircut for each type, first readings that passed, mean",
                         dict(s3=("haircut", {"by_type": True, "passed": True}))),
                        ("S3 alone, a haircut for each type, first readings that passed, median",
                         dict(s3=("haircut", {"by_type": True, "passed": True, "stat": "median"}))),
                        ("S3 alone, recorded figure>=0.30 dropped", dict(s3=("cut", {"cut": 0.30}))),
                        ("S3 alone, recorded figure>=0.31 dropped", dict(s3=("cut", {"cut": 0.31}))),
                        ("S3 alone, recorded figure>=0.32 dropped", dict(s3=("cut", {"cut": 0.32}))),
                        ("S3 alone, recorded figure>=0.33 dropped", dict(s3=("cut", {"cut": 0.33}))),
                        ("S3 alone, recorded figure>=0.34 dropped", dict(s3=("cut", {"cut": 0.34}))),
                        ("S3 alone, recorded figure>=0.35 dropped", dict(s3=("cut", {"cut": 0.35}))),
                        ("S3 alone, recorded figure>=0.36 dropped", dict(s3=("cut", {"cut": 0.36}))),
                        ("S3 alone, recorded figure>=0.40 dropped", dict(s3=("cut", {"cut": 0.40}))),
                        ("S3 alone, recorded figure>=0.43 dropped", dict(s3=("cut", {"cut": 0.43}))),
                        ("S1 alone, declined at the starter default rate", dict(s1=("raw", {}))),
                        ("S1 alone, per-channel ratio unpooled, arrears", dict(s1=("gold", {"r_by": "channel"}))),
                        ("S1 alone, per-channel ratio unpooled, default",
                         dict(s1=("gold", {"r_by": "channel", "outcome": "default"})))):
            print("single %-58s" % lab, {m: round(float(v), 2) for m, v in core.figures(**kw).items()})
        _, fs0 = fit_refer(W, core.g("gold") * core.a("gold"), r_by="shrunk")
        r0_ = fit_refer(W, core.g("gold") * core.a("gold"))[1]["r"][(0, 0)]
        print("forcing: pooled ratio %.3f, jackknife se over underwriters %.4f (%.1f per cent)" % (
            r0_, fs0["se0"], 100 * fs0["se0"] / r0_))
        for k_ in (-2.0, -1.0, 1.0, 2.0):
            sc_ = 1.0 + k_ * fs0["se0"] / r0_
            print("forcing: ratio moved %+.0f se" % k_, {m: round(float(v), 2) for m, v in
                                                        core.figures(s1=("gold", {"r_scale": sc_})).items()})
        wg_ = core.g("gold") * core.a("gold")
        print("ratio estimators on the weighted referrals: every underwriter %.4f, approval share from a random "
              "half %.4f, lenient half less strict half %.4f, terciles %.4f; on the referrals as recorded: %.4f, "
              "%.4f, %.4f, %.4f" % tuple(
                  [fit_refer(W, wg_, split=sp_)[1]["r"][(0, 0)] for sp_ in ("slope", "iv", "half", "tercile")]
                  + [fit_refer(W, wg_, split=sp_, rw=1.0 - W["confirmed"])[1]["r"][(0, 0)]
                     for sp_ in ("slope", "iv", "half", "tercile")]))
        # each lost-step figure under the frames a rebuild of the two made steps could take: which of them the
        # answer blocks can state as a figure
        frames = [({}, {}), ({"split": "iv"}, {}), ({"rw": "recorded"}, {}), ({"rw": "recorded", "split": "iv"}, {}),
                  ({"phi_by": "uwch"}, {}), ({}, SPEC4), ({}, {"bins": BINS3}), ({}, {"weights": "all", "groups": 2}),
                  ({}, {"weights": "all"}), ({"rw": "recorded"}, dict(SPEC4, weights="all"))]
        for lost_ in ("S1", "S2", "S3", "S1+S2", "S1+S3", "S2+S3"):
            ls_ = lost_.split("+")
            rows_ = []
            for f1, f2 in frames:
                rows_.append(core.figures(s1=LOST["S1"] if "S1" in ls_ else ("gold", f1),
                                          s2=LOST["S2"] if "S2" in ls_ else ("gold", f2),
                                          s3=LOST["S3"] if "S3" in ls_ else G))
            print("frames %-6s lost: %s" % (lost_, "; ".join(
                "%s %.3f to %.3f%s" % (m, min(r_[m] for r_ in rows_), max(r_[m] for r_ in rows_),
                                       "" if len({klass(r_[m], m) for r_ in rows_}) == 1 else " (class moves)")
                for m in CH)))
        for oc in ("arrears", "default"):
            _, fs = fit_refer(W, core.g("gold") * core.a("gold"), r_by="shrunk", outcome=oc)
            print("ratio by channel (%s): pooled %.3f, by channel %s, se %s, Q %.2f on 3 df, between-channel "
                  "variance %.4f" % (oc, fit_refer(W, core.g("gold") * core.a("gold"), outcome=oc)[1]["r"][(0, 0)],
                                     np.round(fs["rc"], 3), np.round(fs["se"], 3), fs["q"], fs["tau2"]))
        b1, fr = fit_refer(W, core.g("gold") * core.a("gold"))
        print("refer under automation", np.round(100 * b1, 2), "ratio", round(fr["r"][(0, 0)], 3), "take-up", np.round(fr["phi"][0], 3))
        print("approved rate", np.round(100 * fr["N"].sum(axis=0) / fr["A"].sum(axis=0), 2),
              "starter rate", np.round(100 * fr["M"].sum(axis=0) / fr["K"].sum(axis=0), 2))
        print("leniency range", np.round(np.sort(fr["p"])[[0, 5, 32, 58, 63]], 3))
        for c in np.flatnonzero(REFER):
            m = (~W["fraud"]) & W["true_pass"] & W["rec_pass"] & W["isref"] & (W["ch"] == c)
            print("truth refer %-10s %.2f share of 2027 book %.3f" % (
                CH[c], 100 * W["ystar"][m].mean(),
                m.sum() / ((~W["fraud"]) & W["true_pass"] & W["rec_pass"] & ((W["band"] == 2) | W["isref"]) & (W["ch"] == c)).sum()))

    members = {}
    for m in CH:
        members[m] = {"lines": LINES[m], "truth": tr[m], "golden": gold[m], "family": [b[m] for b in battery],
                      "routes": {"direct": direct[m], "rigorous": rigorous[m]}}
    stumps = {
        "S1": {"axis": "who", "opens": "branch",
               "said_out_loud": "The referrals the underwriters declined were worse than the ones they approved, and "
                                "the starter loans those declines took are a smaller loan on weekly instalments "
                                "whose default and arrears rates are not the standard loan's, so neither book's "
                                "rate is what the refer band will default at once it is approved automatically.",
               "steps_left": 4, "precedents": ["L13", "L51", "N40"]},
        "S2": {"axis": "what", "opens": "online",
               "said_out_loud": "The recorded defaults of the remote channels include application fraud the "
                                "investigations register never reached, and the measure counts genuine borrowers "
                                "only.",
               "steps_left": 4, "precedents": ["L57", "L56", "L53"]},
        "S3": {"axis": "against", "opens": "broker",
               "said_out_loud": "Income evidenced by an introducer follows that introducer's own convention, so "
                                "the loans that passed affordability on it are not the loans that will pass on "
                                "the hub's verification.",
               "steps_left": 4, "precedents": ["L07", "N14", "N35"]},
    }
    for s in stumps:
        stumps[s]["sides"] = {"over": over[s]}
        stumps[s]["one_fact_shortcut"] = {"members": short[s], "component": short[s][opens[s]]}
    figures = []
    for s, m in (("S1", "branch"), ("S2", "online"), ("S3", "broker")):
        figures.append({"id": "CC %s 2027 credit default rate, per cent" % m, "block": "component", "weight": 1.0,
                        "member": m})
    for m in CH:
        figures.append({"id": "%s 2027 rate" % m, "block": "ask", "weight": 1.0, "member": m})
    spec = {
        "task": "task29", "call": "lines", "members": members, "stumps": stumps, "lattice": lattice,
        "falsification": {
            "check": "three statistics of the members' own records on a random half the model was not fitted "
                     "on, each in standard errors, summed as squares (chi-square, three degrees of "
                     "freedom): the two books' defaults per referral, lenient underwriters less strict ones, "
                     "at the fitted ratio; the share of online defaults with four or more payments made; the "
                     "same-customer income gap between the brokers the other half ranks highest and lowest",
            "observes_target": False, "truth": 0.0, "golden": fz["golden"], "rivals": fz["rivals"]},
        "run_routes": run_routes, "figures": figures, "v4_hardened": True,
    }
    return corelib.run(spec)


if __name__ == "__main__":
    sys.exit(main())
