#!/usr/bin/env python3
"""task34 architecture 2: which of six lending books move to lifetime measurement at 31 December 2026.

The world (Kowhai Mutual Bank, invented, New Zealand, NZD): six lending books, each loan's monthly default and payout
simulated January 2019 to December 2026 and its 2027 hazard known. The allowance policy files the test (a book moves
to lifetime measurement where its 2027 twelve-month default rate, balance-weighted over the loans performing at the
balance date, exceeds one and a half times the balance-weighted default rate its loans were approved at, the approval
rate filed per loan). The decision's quantity is each book's 2027 default rate; three independent steps estimate it,
each on its own books and its own records:

  step 1 (hard, S1, when): the two district books. A flood struck the Northern district in January 2023 and the
         Eastern district in February 2026. The excess default rate after a flood builds for about sixteen months and
         then fades; the Northern district's record shows the whole profile, the Eastern district's only its first
         eleven months. Golden: the profile read on the Northern flood by months since the event, scaled on the
         Eastern flood's eleven months, carried through 2027. One notch short: the event fitted as a level shift
         from the event month held at its latest level (the reporting-date setting held flat).
  step 2 (hard, S2, who): the two business books. Exporters' default rate rises after the dollar appreciates and
         importers' falls, each by its own share of foreign-currency trade, which only the business transaction
         accounts record. The response is multiplicative, so with exporters and importers in one book the book-level
         response is convex and averages to nothing in a linear fit. Golden: each borrower's net foreign-currency
         share rebuilt from the account flows and the response fitted on it, carried to 2027 at the reporting-date
         exchange rate. One notch short: a book-level linear sensitivity to the exchange rate.
  step 3 (demanding): the two young consumer books, read at the ages their loans reach in 2027 on the bank's
         seasoning curve. A loan cannot reach 90 days past due before its fourth month, so a book still growing has
         its 2026 record weighted to months that carry little risk; Online personal's lending rose through 2025 and
         settled lower in 2026, so its 2027 book is older than its 2026 book. Short route: the book's own 2026
         default rate, which keeps Online personal under its line.

The admission rule every step uses (the business words "as close to what 2027 will bring as the record honestly
supports"): where two forms nest, the fuller is admitted only when its added parameters raise the log-likelihood by
more than the 5 per cent chi-square (1.92 for one parameter); where they do not nest and carry as many parameters,
a form more than 1.92 below the best is refused; a form of the Northern district's fading excess is refused where,
fitted on the record to December 2025, it misses 2026's observed defaults by more than the 1 per cent two-sided test
(2.58 standard errors). So the record chooses the dollar's window, the age grid, whether a young book has a curve of
its own, whether the Northern excess fades to a floor, and the tail's shape.

Arithmetic on the architect's world; nothing here reads a prompt or solves a task.
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".claude", "skills", "stumping"))
import corelib  # noqa: E402

SEED = 3434
T_OBS = 96              # January 2019 (t=0) to December 2026 (t=95)
T_ALL = 108             # and 2027 (t=96 to 107)
TERM = 60               # every loan is written over five years
PAYOUT = 0.011          # early payout, a month
GRADE_P = (0.45, 0.40, 0.15)
GRADE_M = (0.60, 1.00, 2.20)
THRESH = 1.5            # the policy's test: 2027 rate over the approval rate
BOOKS = ("east", "north", "trade", "agri", "green", "online")
TITLE = {"east": "Eastern district", "north": "Northern district", "trade": "Trade business",
         "agri": "Agri services", "green": "Green", "online": "Online personal"}
# per book: loans on book at January 2019, new loans a month, first month written, base monthly hazard, region event;
# the Northern district's branch network is three times the Eastern's (its main-stream block plus a second block of
# loans on its own stream, seed plus 81); the two business books each carry a second block half their main-stream size
# (seed plus 83 for Trade business, plus 82 for Agri services); Online personal's loans are wholly on their own stream
# (seed plus 71)
DIALS = {
    "east":   dict(n0=11000, inflow=270, start=0,  base=0.00160, event=85, amp=2.2, sc=1.88),
    "north":  dict(n0=11500, inflow=280, start=0,  base=0.00195, event=48, amp=3.3, sc=1.36,
                   extra=(81, 23000, 560)),
    "trade":  dict(n0=7600,  inflow=180, start=0,  base=0.00205, emean=0.0, esd=0.62, sc=1.66,
                   extra=(83, 3800, 90)),
    "agri":   dict(n0=7200,  inflow=170, start=0,  base=0.00150, emean=0.20, esd=0.70, sc=1.27,
                   extra=(82, 3600, 85)),
    "green":  dict(n0=0,     inflow=520, start=80, base=0.00220, sc=1.41),
    # Online personal: new lending rose from 500 to 2,000 a month through 2025 and settled at 1,100 a month in 2026
    "online": dict(n0=0,     inflow=(500, 2000, 1100), start=72, base=0.00235, sc=1.06, own=71),
}
FX_C = 9.0              # a full exporter's hazard rises exp(9 x the 12-month log appreciation, lagged six months)
LAG = (6, 18)           # the response reads the exchange rate's move from 18 to 6 months back
PEAK, HALF, SPIKE = 18.0, 7.0, 0.5   # the flood profile: a spike at half the wave's height, the wave's peak at 18, halving every seven months
ADMIT = 1.92            # the admission rule: half the 5 per cent chi-square on one degree of freedom
BACKTEST_Z = 2.58       # the Northern tail's one-year back-test: the 1 per cent two-sided test


SEASON = dict(early=0.10, c0=0.55, c1=0.95, pk=16.0, delay=3)


def season(a):
    """The bank's seasoning curve: a loan cannot reach 90 days past due before its fourth month (first-payment
    write-offs apart, at a tenth of the base), then its hazard rises to a peak about sixteen months later and
    settles."""
    a = np.asarray(a, float)
    s = SEASON
    x = np.clip(a - s["delay"], 0, None) / s["pk"]
    return np.where(a < s["delay"], s["early"], s["c0"] + s["c1"] * x * np.exp(1.0 - x))


def inflow_path(d):
    """New loans a month from the book's first month: a constant, or (first, peak, settled) for a book whose lending
    rose evenly over its first twelve months and then settled."""
    n = T_OBS - d["start"]
    v = d["inflow"]
    if not isinstance(v, tuple):
        return v
    a, b, c = v
    return np.array([a + (b - a) * i / 11.0 if i < 12 else c for i in range(n)])


def cal(t):
    """Calendar conditions: the 2023 to 2024 rate rises lift every hazard; 2025 on at 1.05, held into 2027."""
    t = np.asarray(t)
    y = 2019 + t // 12
    return np.where(y <= 2022, 1.0, np.where(y <= 2024, 1.18, 1.05))


def flood(m):
    """The excess after a flood: a short spike of disruption (peaking about two and a half months in) and a larger
    wave of financial distress that builds from month six to its peak and then halves every HALF months."""
    m = np.asarray(m, float)
    mm = np.clip(m, 0, None)
    spike = (mm / 2.5) * np.exp(1.0 - mm / 2.5)
    wave = np.where(mm < 6, 0.0, np.where(mm <= PEAK, ((mm - 6.0) / (PEAK - 6.0)) ** 2,
                                           np.exp(-np.log(2) * (mm - PEAK) / HALF)))
    return np.where(m < 0, 0.0, SPIKE * spike + wave)


FX_SEED = SEED + 61     # the index's month-to-month movement: its own stream, never the main one
FX_LEVEL = 71.0         # the published index's points at the path's 1.00
FX_AR, FX_SD = 0.55, 0.0032


def fx_points():
    """The trade-weighted index as published, index points, monthly January 2019 to December 2026: the path below
    times the month-to-month movement every published monthly average carries (an AR(1) in logs, coefficient 0.55,
    innovation sd 0.0032, on its own stream), at two decimals. The pack publishes these 96 values as they are."""
    rng = np.random.default_rng(FX_SEED)
    wig = np.zeros(T_OBS)
    x = 0.0
    for t in range(T_OBS):
        x = FX_AR * x + rng.normal(0, FX_SD)
        wig[t] = x
    raw = FX_LEVEL * fx_trend()[:T_OBS] * np.exp(wig)
    return np.array([float("%.2f" % v) for v in raw])


def fx_path():
    """The index as core.py reads it: the published points over 71, January 2019 to December 2026, held at December
    2026 through 2027 (the policy's 2027 setting). The world's hazards and every estimator read this one array."""
    pts = fx_points()
    return np.concatenate([pts, np.full(T_ALL - T_OBS, pts[-1])]) / FX_LEVEL


def fx_trend():
    """The index's path under the monthly movement, January 2019 to December 2027 (held from December 2026)."""
    x = np.ones(T_ALL)
    for t in range(T_ALL):
        if t < 24:
            v = 1.0
        elif t < 36:
            v = 1.0 - 0.10 * (t - 23) / 12.0          # 2021: the dollar falls ten per cent
        elif t < 48:
            v = 0.90
        elif t < 60:
            v = 0.90 + 0.07 * (t - 47) / 12.0         # 2023: it recovers seven points
        elif t < 86:
            v = 0.97
        elif t < 93:
            v = 0.97 + 0.16 * (t - 85) / 7.0          # March to September 2026: up sixteen points
        else:
            v = 1.13
        x[t] = v
    return x


FX = fx_path()


def fx_delta(t, lag=LAG, form="log"):
    t = np.asarray(t)
    a = FX[np.clip(t - lag[0], 0, T_ALL - 1)]
    b = FX[np.clip(t - lag[1], 0, T_ALL - 1)]
    return np.log(a / b) if form == "log" else a / b - 1.0


# ---------------------------------------------------------------- the world

def _draw(rng, b, n0, inflow, start):
    inflow = inflow_path(dict(DIALS[b], inflow=inflow, start=start))
    """One block of a book's loans and their monthly draws, in the main stream's order (origination, grade, amount,
    the business borrowers' shares and industry code, the default and payout uniforms, the shares as the flows read
    them)."""
    d = DIALS[b]
    o0 = -rng.integers(0, TERM - 1, n0)
    on = np.repeat(np.arange(start, T_OBS), rng.poisson(inflow, T_OBS - start))
    o = np.concatenate([o0, on]).astype(int)
    n = len(o)
    grade = rng.choice(3, n, p=GRADE_P)
    amount = np.round(np.exp(rng.normal(np.log(26000 if b in ("trade", "agri") else 17000), 0.45, n)), -2)
    e = np.zeros(n)
    ind = np.zeros(n, int)
    if "emean" in d:
        e = np.clip(rng.normal(d["emean"], d["esd"], n), -1.0, 1.0)
        # the register's industry code: exporter-leaning (1), importer-leaning (2) or other (0); it follows the
        # sign of the borrower's own foreign-currency share only loosely
        lean = np.where(e > 0.25, 1, np.where(e < -0.25, 2, 0))
        agree = rng.random(n) < 0.55
        ind = np.where(agree, lean, rng.choice(3, n))
    ud = rng.random((n, T_ALL))
    up = rng.random((n, T_ALL))
    e12 = np.clip(e + rng.normal(0, 0.09, n), -1, 1) if "emean" in d else e
    e24 = np.clip(e + rng.normal(0, 0.065, n), -1, 1) if "emean" in d else e
    return dict(o=o, grade=grade, amount=amount, e=e, ind=ind, ud=ud, up=up, e_obs12=e12, e_obs24=e24)


def build_world(seed=SEED):
    """Every book's loans on the main stream in BOOKS order, except a book with "own" (its loans wholly on its own
    stream, seed plus that offset) and a book with "extra" (a second block of loans on its own stream, appended)."""
    rng = np.random.default_rng(seed)
    W = {}
    for b in BOOKS:
        d = DIALS[b]
        if "own" in d:
            B = _draw(np.random.default_rng(seed + d["own"]), b, d["n0"], d["inflow"], d["start"])
        else:
            B = _draw(rng, b, d["n0"], d["inflow"], d["start"])
        if "extra" in d:
            off, xn0, xin = d["extra"]
            X = _draw(np.random.default_rng(seed + off), b, xn0, xin, d["start"])
            B = {k: np.concatenate([B[k], X[k]]) for k in B}
        o, grade, amount, e, ind, ud, up = (B[k] for k in ("o", "grade", "amount", "e", "ind", "ud", "up"))
        n = len(o)
        t = np.arange(T_ALL)[None, :]
        age = t - o[:, None]
        live = (age >= 0) & (age < TERM)
        h = d["base"] * np.array(GRADE_M)[grade][:, None] * season(np.clip(age, 0, None)) * cal(t)
        if "event" in d:
            h = h * (1.0 + d["amp"] * flood(t - d["event"]))
        if "emean" in d:
            h = h * np.exp(FX_C * e[:, None] * fx_delta(t))
        h = np.where(live, np.minimum(h, 0.5), 0.0)
        dflt = live & (ud < h) & (t < T_OBS)
        pay = live & ~dflt & (up < PAYOUT) & (t < T_OBS)
        ev = dflt | pay
        first = np.where(ev.any(1), ev.argmax(1), 10 ** 6)
        mature = o + TERM
        exit_t = np.minimum(first, mature)
        defaulted = (first < mature) & dflt[np.arange(n), np.minimum(first, T_ALL - 1)]
        at_risk = live & (t < np.minimum(exit_t, T_OBS)[:, None] + 1) & (t <= np.minimum(exit_t, T_OBS - 1)[:, None])
        # performing at the balance date: written by December 2026 and still on book after it
        perf = (o <= T_OBS - 1) & (exit_t > T_OBS - 1) & (o + TERM > T_OBS)
        a95 = T_OBS - 1 - o
        rate = 0.089
        bal = amount * ((1 + rate / 12) ** TERM - (1 + rate / 12) ** np.clip(a95 + 1, 0, TERM)) / ((1 + rate / 12) ** TERM - 1)
        # the approval rate on the register: the scorecard's twelve-month rate at approval, base conditions
        a12 = np.arange(12)
        hp = d["base"] * np.array(GRADE_M)[grade][:, None] * season(a12)[None, :]
        p_app = np.round(d["sc"] * (1.0 - np.prod(1.0 - hp, axis=1)), 4)
        # truth: each performing loan's 2027 default chance, payout competing, maturity ending it
        h27 = h[:, T_OBS:]
        W[b] = dict(o=o, n=n, grade=grade, amount=amount, e=e, ind=ind, h27=h27.copy(), dflt=dflt[:, :T_OBS].copy(),
                    exit_t=exit_t, defaulted=defaulted, at_risk=at_risk[:, :T_OBS].copy(), perf=perf,
                    bal=np.where(perf, bal, 0.0), p_app=p_app, e_obs12=B["e_obs12"], e_obs24=B["e_obs24"])
        del h, ud, up, pay, ev, live, age, B
    return W


def incidence(h27, q):
    """Twelve-month default chance from monthly hazards with a competing payout rate."""
    s = np.ones(h27.shape[0])
    p = np.zeros(h27.shape[0])
    for k in range(h27.shape[1]):
        p += s * h27[:, k]
        s *= np.clip(1.0 - h27[:, k] - q * (h27[:, k] > 0), 0, 1)
    return p


def book_rate(W, b, h27, q=PAYOUT):
    w = W[b]
    pf = w["perf"]
    return 100.0 * float(np.sum(w["bal"][pf] * incidence(h27[pf], q)) / np.sum(w["bal"][pf]))


def line_of(W, b):
    w = W[b]
    pf = w["perf"]
    return 100.0 * THRESH * float(np.sum(w["bal"][pf] * w["p_app"][pf]) / np.sum(w["bal"][pf]))


# ---------------------------------------------------------------- the estimators (on what the files hold)

def panel(W, ekey="e_obs12"):
    """Loan-month cells: book, grade, age (months), calendar month, exposure bin; exposure, defaults, mean shares."""
    parts = []
    for bi, b in enumerate(BOOKS):
        w = W[b]
        ii, tt = np.nonzero(w["at_risk"])
        a = tt - w["o"][ii]
        y = w["dflt"][ii, tt].astype(float)
        e12, e24 = w["e_obs12"][ii], w["e_obs24"][ii]
        eb = np.round(w[ekey][ii] * 10).astype(int) + 10
        key = ((w["grade"][ii] * TERM + a) * T_OBS + tt) * 21 + eb
        uq, inv = np.unique(key, return_inverse=True)
        n = np.bincount(inv).astype(float)
        parts.append(dict(book=np.full(len(uq), bi), grade=uq // (21 * T_OBS * TERM), age=(uq // (21 * T_OBS)) % TERM,
                          t=(uq // 21) % T_OBS, eb=uq % 21, n=n, y=np.bincount(inv, weights=y),
                          e12=np.bincount(inv, weights=e12) / n, e24=np.bincount(inv, weights=e24) / n))
    return {k: np.concatenate([p[k] for p in parts]) for k in parts[0]}


def payout_rate(W):
    n = d = 0.0
    for b in BOOKS:
        w = W[b]
        ar = w["at_risk"][:, :T_OBS]
        n += ar.sum()
        pay = (w["exit_t"] < T_OBS) & ~w["defaulted"] & (w["exit_t"] < w["o"] + TERM)
        d += pay.sum()
    return d / n


def poisson_fit(X, y, off, iters=30):
    beta = np.zeros(X.shape[1])
    beta[0] = np.log(max(y.sum(), 1) / np.exp(off).sum())
    for _ in range(iters):
        eta = X @ beta + off
        mu = np.exp(eta)
        z = eta - off + (y - mu) / mu
        XtW = X.T * mu
        new = np.linalg.solve(XtW @ X + 1e-8 * np.eye(X.shape[1]), XtW @ z)
        if np.max(np.abs(new - beta)) < 1e-9:
            beta = new
            break
        beta = new
    return beta


def aggregate(keys, y, n, x=None):
    """Sum defaults and exposure over unique key rows (x averaged by exposure)."""
    k = np.stack(keys, 1)
    uq, inv = np.unique(k, axis=0, return_inverse=True)
    inv = inv.ravel()
    ns = np.bincount(inv, weights=n)
    s = np.bincount(inv, weights=y)
    xs = None if x is None else np.bincount(inv, weights=x * n) / ns
    return uq, ns, s, xs


class Model:
    """A Poisson hazard on loan-month cells: book, grade, age bin, calendar year; optional exchange-rate terms."""

    def __init__(self, P, mask, bin_w=3, fx=None, lag=LAG, form="log", ecol="e12", years=True):
        self.bin_w, self.fx, self.lag, self.form, self.ecol, self.years = bin_w, fx, lag, form, ecol, years
        ab = np.minimum(P["age"][mask] // bin_w, (TERM - 1) // bin_w)
        yr = P["t"][mask] // 12
        bk = P["book"][mask]
        gr = P["grade"][mask]
        y = P["y"][mask]
        nn = P["n"][mask]
        xfx = None
        if fx == "borrower":
            xfx = P[ecol][mask] * fx_delta(P["t"][mask], lag, form)
            keys = [bk, gr, ab, yr, P["t"][mask], P["eb"][mask]]
        elif fx == "book":
            xfx = fx_delta(P["t"][mask], lag, form)
            keys = [bk, gr, ab, yr, P["t"][mask]]
        else:
            keys = [bk, gr, ab, yr]
        uq, n, s, xs = aggregate(keys, y, nn, xfx)
        self.nb = (TERM - 1) // bin_w + 1
        X = self.design(uq[:, 0], uq[:, 1], uq[:, 2], uq[:, 3], xs)
        self.beta = poisson_fit(X, s, np.log(n))
        mu = n * np.exp(X @ self.beta)
        self.ll = float(np.sum(s * np.log(np.where(mu > 0, mu, 1.0)) - mu))

    def design(self, bk, gr, ab, yr, xs=None):
        cols = [np.ones(len(bk))]
        for j in range(1, len(BOOKS)):
            cols.append((bk == j).astype(float))
        for j in (1, 2):
            cols.append((gr == j).astype(float))
        for j in range(1, self.nb):
            cols.append((ab == j).astype(float))
        if self.years:
            for j in range(1, 8):
                cols.append((yr == j).astype(float))
        if self.fx == "borrower":
            cols.append(np.where(bk >= 2, np.where(bk <= 3, xs, 0.0), 0.0))
        elif self.fx == "book":
            for j in (2, 3):
                cols.append(np.where(bk == j, xs, 0.0))
        return np.stack(cols, 1)

    def hazard27(self, W, b, year_held=7, e=None):
        """Monthly 2027 hazards for the book's performing loans, conditions held at the year given."""
        w = W[b]
        bi = BOOKS.index(b)
        n = w["n"]
        t = np.arange(T_OBS, T_ALL)
        age = t[None, :] - w["o"][:, None]
        live = (age >= 0) & (age < TERM)
        ab = np.minimum(np.clip(age, 0, None) // self.bin_w, self.nb - 1)
        out = np.zeros((n, 12))
        for k in range(12):
            if self.fx == "borrower":
                xs = (w["e_obs" + self.ecol[1:]] if e is None else e) * fx_delta(t[k], self.lag, self.form)
            elif self.fx == "book":
                xs = np.full(n, fx_delta(t[k], self.lag, self.form))
            else:
                xs = None
            if isinstance(year_held, tuple):
                X = np.mean([self.design(np.full(n, bi), w["grade"], ab[:, k], np.full(n, yh), xs)
                             for yh in year_held], axis=0)
            else:
                X = self.design(np.full(n, bi), w["grade"], ab[:, k], np.full(n, year_held), xs)
            out[:, k] = np.exp(X @ self.beta)
        return np.where(live, out, 0.0)

    def expected(self, P, mask):
        ab = np.minimum(P["age"][mask] // self.bin_w, self.nb - 1)
        xs = None
        if self.fx == "borrower":
            xs = P[self.ecol][mask] * fx_delta(P["t"][mask], self.lag, self.form)
        elif self.fx == "book":
            xs = fx_delta(P["t"][mask], self.lag, self.form)
        X = self.design(P["book"][mask], P["grade"][mask], ab, P["t"][mask] // 12, xs)
        return P["n"][mask] * np.exp(X @ self.beta)


def event_mask(P):
    """Loan-months outside both floods' reach (the Northern book from January 2023, the Eastern from February 2026)."""
    bk, t = P["book"], P["t"]
    return ~(((bk == 0) & (t >= DIALS["east"]["event"])) | ((bk == 1) & (t >= DIALS["north"]["event"])))


def oe_by_month(P, model, bi, ev):
    m_all = P["t"] - ev
    msk = (P["book"] == bi) & (m_all >= 0)
    ex = model.expected(P, msk)
    m = m_all[msk]
    O = np.bincount(m, weights=P["y"][msk])
    E = np.bincount(m, weights=ex)
    return O, E


def flood_forms(W, P, base_model):
    """Step 1's battery: the Northern flood's profile by months since the event, smoothed, scaled on the Eastern
    flood's first months, and the Northern book's residual excess carried. Returns {form: {east, north}}."""
    q = payout_rate(W)
    On, En = oe_by_month(P, base_model, 1, DIALS["north"]["event"])
    Oe, Ee = oe_by_month(P, base_model, 0, DIALS["east"]["event"])
    forms = {}
    halves = []
    for win in (1, 3, 5):
        k = np.ones(win) / win
        rn = np.convolve(On, k, "same") / np.convolve(En, k, "same") - 1.0
        rn_len = len(rn)
        for scale in ("ratio", "lsq"):
            for lo in (0, 3):
                mm = np.arange(lo, len(Oe))
                if scale == "ratio":
                    A = (Oe[mm].sum() - Ee[mm].sum()) / np.sum(Ee[mm] * rn[mm])
                else:
                    r_e = Oe[mm] / Ee[mm] - 1.0
                    A = np.sum(r_e * rn[mm] * Ee[mm]) / np.sum(rn[mm] ** 2 * Ee[mm])
                res = {}
                for b, ev, amp in (("east", DIALS["east"]["event"], A), ("north", DIALS["north"]["event"], 1.0)):
                    h = base_model.hazard27(W, b)
                    m27 = np.arange(T_OBS, T_ALL) - ev
                    if b == "east":
                        mult = 1.0 + amp * rn[np.clip(m27, 0, rn_len - 1)]
                    else:   # the Northern flood's own fading excess, fitted from its peak on and carried a year
                        m0 = 18 if lo == 0 else 24
                        mm = np.arange(m0, len(On))
                        ok = rn[mm] > 0
                        wt = En[mm][ok] if scale == "ratio" else np.ones(ok.sum())
                        sl, ic = np.polyfit(mm[ok], np.log(rn[mm][ok]), 1, w=np.sqrt(wt))
                        mult = 1.0 + np.exp(ic + sl * m27)
                    res[b] = book_rate(W, b, h * mult[None, :], q)
                    if b == "north":
                        res["north_halflife"] = -np.log(2) / sl
                forms["smooth %d, %s, from month %d" % (win, scale, lo)] = {k: v for k, v in res.items() if k != "north_halflife"}
                halves.append(res["north_halflife"])
    flood_forms.halves = halves
    return forms


def flood_routes(W, P, base_model):
    """The ways a run reads the floods short of the profile."""
    q = payout_rate(W)
    On, En = oe_by_month(P, base_model, 1, DIALS["north"]["event"])
    Oe, Ee = oe_by_month(P, base_model, 0, DIALS["east"]["event"])
    he, hn = base_model.hazard27(W, "east"), base_model.hazard27(W, "north")
    r = {}
    # one notch short: each flood a level shift from its month, held at the level of its latest three months
    r["latest"] = {"east": book_rate(W, "east", he * (Oe[-3:].sum() / Ee[-3:].sum()), q),
                   "north": book_rate(W, "north", hn * (On[-3:].sum() / En[-3:].sum()), q)}
    # the event as a step over all its months
    r["step"] = {"east": book_rate(W, "east", he * (Oe.sum() / Ee.sum()), q),
                 "north": book_rate(W, "north", hn * (On.sum() / En.sum()), q)}
    # a linear trend in the excess over the Eastern flood's own months, carried on (generous)
    m = np.arange(len(Oe))
    re = Oe / Ee - 1.0
    sl, ic = np.polyfit(m, re, 1, w=np.sqrt(Ee))
    m27 = np.arange(T_OBS, T_ALL) - DIALS["east"]["event"]
    r["trend"] = {"east": book_rate(W, "east", he * (1.0 + np.clip(ic + sl * m27, 0, None))[None, :], q),
                  "north": book_rate(W, "north", hn * (On[-3:].sum() / En[-3:].sum()), q)}
    # the floods left out of the fit and out of the forecast (cut-off)
    r["cut"] = {"east": book_rate(W, "east", he, q), "north": book_rate(W, "north", hn, q)}
    # over-corrected: the Northern flood's peak excess held for every 2027 month
    rn = np.convolve(On, np.ones(3) / 3, "same") / np.convolve(En, np.ones(3) / 3, "same") - 1.0
    A = (Oe.sum() - Ee.sum()) / np.sum(Ee * rn[:len(Oe)])
    r["over"] = {"east": book_rate(W, "east", he * (1.0 + A * rn.max()), q),
                 "north": book_rate(W, "north", hn * (1.0 + rn.max()), q)}
    return r, dict(On=On, En=En, Oe=Oe, Ee=Ee, A=A)


def _decay_nll(O, E, m, a, b, c):
    mu = E * (1.0 + c + np.exp(a + b * m))
    return -float(np.sum(O * np.log(mu) - mu))


def decay_mle(O, E, m, floor=False, cfix=None):
    """The Northern excess as an exponential decay by Poisson likelihood on the raw months, observed ~ expected x
    (1 + c + exp(a + b m)); c free and at or above zero with floor, fixed at cfix if given, else zero. Returns
    (a, b, c, log-likelihood)."""
    from scipy.optimize import minimize
    r = np.where(E > 0, O / E - 1.0, 0.0)
    ok = r > 0
    sl, ic = np.polyfit(m[ok], np.log(r[ok]), 1, w=np.sqrt(E[ok]))
    opt = {"xatol": 1e-10, "fatol": 1e-12, "maxiter": 40000, "maxfev": 40000}
    if floor and cfix is None:
        best = None
        for c0 in (0.01, 0.1, 0.3):
            res = minimize(lambda th: _decay_nll(O, E, m, th[0], th[1], np.exp(th[2])), [ic, sl, np.log(c0)],
                           method="Nelder-Mead", options=opt)
            if best is None or res.fun < best.fun:
                best = res
        return float(best.x[0]), float(best.x[1]), float(np.exp(best.x[2])), -float(best.fun)
    c = 0.0 if cfix is None else cfix
    res = minimize(lambda th: _decay_nll(O, E, m, th[0], th[1], c), [ic, sl], method="Nelder-Mead", options=opt)
    return float(res.x[0]), float(res.x[1]), c, -float(res.fun)


def decay_wls_floor(O, E, m):
    """The judge's form: c + exp(a + b m), c at or above zero, by least squares on the raw observed over expected less
    one, weighted by the expected defaults. Returns (a, b, c)."""
    from scipy.optimize import least_squares
    r = O / E - 1.0
    ok = r > 0
    sl, ic = np.polyfit(m[ok], np.log(r[ok]), 1, w=np.sqrt(E[ok]))
    w = np.sqrt(E)
    best = None
    for c0 in (0.0, 0.1, 0.3):
        res = least_squares(lambda th: w * (r - th[2] - np.exp(th[0] + th[1] * m)), [ic, sl, c0],
                            bounds=([-np.inf, -np.inf, 0.0], [np.inf, np.inf, np.inf]))
        if best is None or res.cost < best.cost:
            best = res
    return float(best.x[0]), float(best.x[1]), float(best.x[2])


def loghr_mle(O, E, m):
    """The Northern hazard ratio's logarithm decaying exponentially to nothing, observed ~ expected x
    exp(exp(a + b m)), by Poisson likelihood (two parameters, as many as the excess decay). Returns (a, b,
    log-likelihood)."""
    from scipy.optimize import minimize
    a0, b0, _, _ = decay_mle(O, E, m)
    opt = {"xatol": 1e-10, "fatol": 1e-12, "maxiter": 40000, "maxfev": 40000}
    best = None
    for st in ([a0 - 0.7, b0 * 0.7], [a0 - 0.4, b0 * 0.85], [a0 - 1.0, b0 * 0.55]):
        res = minimize(lambda th: -float(np.sum(O * (np.log(E) + np.exp(th[0] + th[1] * m))
                                                 - E * np.exp(np.exp(th[0] + th[1] * m)))), st,
                       method="Nelder-Mead", options=opt)
        if best is None or res.fun < best.fun:
            best = res
    return float(best.x[0]), float(best.x[1]), -float(best.fun)


def tail_fits(On, En, upto):
    """Every form of the Northern excess's fade, fitted on the months since the flood before `upto`: each as
    (multiplier on the bank-wide hazard at months m, its admission test). The forms: from every peak month 17 to 30,
    the exponential decay of the excess by likelihood, to a free floor by likelihood and by weighted least squares on
    the raw months (a floor admitted only where the likelihood ratio of the free floor over none passes 3.84), to a
    fixed floor of 0.30 by likelihood (refused: a floor the record does not estimate), by
    weighted least squares on the logged three-month means, and the logarithm of the hazard ratio decaying (admitted
    where its log-likelihood is within 1.92 of the excess decay's with as many parameters); the ratio itself decaying
    to nothing (refused: it carries the district under its unflooded base); and on the last year's straight line, by
    month and by quarter (clipped at one)."""
    O, E = On[:upto], En[:upto]
    k3 = np.ones(3) / 3
    rn = np.convolve(O, k3, "same") / np.convolve(E, k3, "same") - 1.0
    out = {}
    for m0 in range(17, 31):
        mm = np.arange(m0, upto)
        a, b, _, llx = decay_mle(O[mm], E[mm], mm)
        out["Northern tail by likelihood from month %d" % m0] = (
            lambda m, a=a, b=b: 1.0 + np.exp(a + b * m), dict(kind="decay"))
        a2, b2, c2, llf = decay_mle(O[mm], E[mm], mm, floor=True)
        lrf = 2.0 * (llf - llx)
        out["Northern tail to a floor by likelihood from month %d" % m0] = (
            lambda m, a=a2, b=b2, c=c2: 1.0 + c + np.exp(a + b * m),
            dict(kind="floor", lr=lrf, c=c2, ok=lrf > 2 * ADMIT))
        a5, b5, _, ll5 = decay_mle(O[mm], E[mm], mm, cfix=0.30)
        out["Northern tail to a fixed floor of 0.30 by likelihood from month %d" % m0] = (
            lambda m, a=a5, b=b5: 1.30 + np.exp(a + b * m),
            dict(kind="fixed floor", lr=lrf, c=c2, lr30=2.0 * (llf - ll5) if c2 < 0.30 else 0.0, ok=False))
        a3, b3, c3 = decay_wls_floor(O[mm], E[mm], mm)
        out["Northern tail to a floor by weighted least squares from month %d" % m0] = (
            lambda m, a=a3, b=b3, c=c3: 1.0 + c + np.exp(a + b * m),
            dict(kind="floor", lr=lrf, c=c3, ok=lrf > 2 * ADMIT))
        ok = rn[mm] > 0
        sl, ic = np.polyfit(mm[ok], np.log(rn[mm][ok]), 1, w=np.sqrt(E[mm][ok]))
        out["Northern tail by weighted least squares on logged means from month %d" % m0] = (
            lambda m, a=ic, b=sl: 1.0 + np.exp(a + b * m), dict(kind="decay"))
        a4, b4, ll4 = loghr_mle(O[mm], E[mm], mm)
        out["Northern log hazard ratio decaying, by likelihood from month %d" % m0] = (
            lambda m, a=a4, b=b4: np.exp(np.exp(a + b * m)),
            dict(kind="shape", dll=ll4 - llx, ok=ll4 - llx >= -ADMIT))
        bt = poisson_fit(np.stack([np.ones(len(mm)), mm], 1), O[mm], np.log(E[mm]))
        out["Northern hazard ratio decaying to nothing, by likelihood from month %d" % m0] = (
            lambda m, a=bt[0], b=bt[1]: np.exp(a + b * m), dict(kind="below base", ok=False))
    mm = np.arange(upto - 12, upto)
    sl, ic = np.polyfit(mm, O[mm] / E[mm], 1, w=np.sqrt(E[mm]))
    out["Northern observed over expected on the last year's straight line"] = (
        lambda m, a=ic, b=sl: np.clip(a + b * m, 1.0, None), dict(kind="line"))
    qm = np.array([upto - 12 + 1 + 3 * i for i in range(4)], float)
    qo = np.array([O[upto - 12 + 3 * i:upto - 9 + 3 * i].sum() / E[upto - 12 + 3 * i:upto - 9 + 3 * i].sum()
                   for i in range(4)])
    qe = np.array([E[upto - 12 + 3 * i:upto - 9 + 3 * i].sum() for i in range(4)])
    sl, ic = np.polyfit(qm, qo, 1, w=np.sqrt(qe))
    out["Northern observed over expected on the last year's quarterly straight line"] = (
        lambda m, a=ic, b=sl: np.clip(a + b * m, 1.0, None), dict(kind="line"))
    for nm, n in (("the last year's level", 12), ("the last six months' level", 6), ("the last three months' level", 3)):
        out["Northern excess held at %s" % nm] = (
            lambda m, r=float(O[upto - n:upto].sum() / E[upto - n:upto].sum()): np.full(len(np.atleast_1d(m)), r),
            dict(kind="hold", ok=False))
    return out


def backtest(On, En, mult, upto):
    """A form fitted on the months before `upto` read against the twelve months from `upto`: (z, predicted observed
    over expected, observed), z the observed defaults less the predicted over the predicted's square root."""
    m = np.arange(upto, upto + 12)
    Eh = float(np.sum(En[m] * mult(m)))
    Ob = float(On[m].sum())
    return (Ob - Eh) / np.sqrt(Eh), Eh / float(En[m].sum()), Ob / float(En[m].sum())


def north_tail(W, P, base_model, gold_east):
    """Step 1's Northern tail beyond the golden's: every form tail_fits() gives, fitted on the whole record and
    carried through 2027, and the record's tests that admit or refuse it. A form is admitted where its own test passes
    (a floor's likelihood ratio, a shape's log-likelihood) and, fitted on the record to December 2025, it predicts
    2026's observed defaults within BACKTEST_Z standard errors. The Eastern rate stays at the golden. Also 2026's own
    slope (log-linear, likelihood ratio against flat), the flat holds' figures, and the lowest quarterly observed over
    expected since the flood's third month (the floor a form decaying to nothing crosses)."""
    from math import erfc, sqrt
    q = payout_rate(W)
    On, En = oe_by_month(P, base_model, 1, DIALS["north"]["event"])
    L = len(On)
    hn = base_model.hazard27(W, "north")
    m27 = np.arange(T_OBS, T_ALL) - DIALS["north"]["event"]
    full, early = tail_fits(On, En, L), tail_fits(On, En, L - 12)
    forms, refused, tests_bt = {}, {}, {}
    for name, (mult, meta) in full.items():
        rate = book_rate(W, "north", hn * mult(m27)[None, :], q)
        z, pr, ob = backtest(On, En, early[name][0], L - 12)
        tests_bt[name] = dict(z=z, predicted=pr, observed=ob, rate=rate, mean27=float(np.mean(mult(m27))),
                              **{k: (bool(v) if isinstance(v, (bool, np.bool_)) else v) for k, v in meta.items()})
        why = []
        if meta.get("ok") is False:
            why.append({"floor": "the floor's likelihood ratio %.2f under 3.84" % meta.get("lr", 0.0),
                        "shape": "log-likelihood %.2f below the excess decay's" % -meta.get("dll", 0.0),
                        "below base": "its 2027 ratio %.3f under one" % float(np.mean(mult(m27))),
                        "hold": "a hold",
                        "fixed floor": "a floor the record does not estimate (its free floor %.2f, likelihood ratio %.2f "
                                       "over none, under 3.84; the 0.30 floor against the free fit %.2f)" % (
                                           meta.get("c", 0.0), meta.get("lr", 0.0), meta.get("lr30", 0.0))}[meta["kind"]])
        if abs(z) > BACKTEST_Z:
            why.append("its 2026 back-test %.2f standard errors off" % z)
        if why:
            refused[name] = (rate, "; ".join(why))
        else:
            forms[name] = {"east": gold_east, "north": rate}
    mm = np.arange(L - 12, L)
    X = np.stack([np.ones(12), mm - mm.mean()], 1)
    bt = poisson_fit(X, On[mm], np.log(En[mm]))
    mu1 = En[mm] * np.exp(X @ bt)
    mu0 = En[mm] * On[mm].sum() / En[mm].sum()
    lr = 2.0 * float(np.sum(On[mm] * np.log(mu1) - mu1) - np.sum(On[mm] * np.log(mu0) - mu0))
    holds = {k: book_rate(W, "north", hn * (On[L - n:].sum() / En[L - n:].sum()), q)
             for k, n in (("2026's level", 12), ("the last six months", 6), ("the last three months", 3))}
    levels = {k: float(On[L - n:].sum() / En[L - n:].sum()) for k, n in (("2026's level", 12),
              ("the last six months", 6), ("the last three months", 3))}
    lr30 = {}
    for m0 in range(17, 31):
        mw = np.arange(m0, L)
        a, b, c, llf = decay_mle(On[mw], En[mw], mw, floor=True)
        ll3 = decay_mle(On[mw], En[mw], mw, cfix=0.30)[3]
        lr30[m0] = 2.0 * (llf - ll3) if c < 0.30 else 0.0
    qlow = min(float(On[i:i + 3].sum() / En[i:i + 3].sum()) for i in range(3, L - 2, 3))
    tests = dict(lr30=lr30, slope=float(bt[1]), slope_lr=lr, slope_p=erfc(sqrt(max(lr, 0) / 2.0)),
                 quarters=[float(On[i:i + 3].sum() / En[i:i + 3].sum()) for i in range(L - 12, L, 3)],
                 holds=holds, levels=levels, quarter_low=qlow, backtest=tests_bt,
                 refused={k: [float(v[0]), v[1]] for k, v in refused.items()})
    return forms, tests


# the windows tried: the full grid from 4 to 6 months back by 17 to 21, and the refused windows around it
LAGS = ((6, 18), (6, 19), (6, 20), (6, 21), (5, 18), (5, 19), (5, 20), (5, 21), (4, 18), (4, 19), (4, 20), (4, 21),
        (5, 17), (7, 19), (6, 17), (4, 16), (8, 20), (6, 12), (6, 24), (0, 12), (3, 15), (12, 24))
FULL_LAGS = ((6, 18), (5, 18))   # every share basis, move form and admitted age grid; the other admitted windows two forms
BINS = (1, 2, 3, 4, 6)           # the age grids tried, in months


def fx_lag_test(P, mask):
    """The lag the business books' record chooses: each window's log-likelihood on the borrower-level fit (as many
    parameters in every window); a window more than ADMIT below the best is refused."""
    ll = {lag: Model(P, mask, fx="borrower", lag=lag).ll for lag in LAGS}
    best = max(ll.values())
    return {lag: (v - best, bool(v - best >= -ADMIT)) for lag, v in ll.items()}


def bin_test(P, mask):
    """The age grid the record chooses: each grid's log-likelihood on the loan-month cells (the bank-wide model with
    the business borrowers' dollar term, outside both floods), each grid refused where a finer grid that nests it
    raises the log-likelihood by more than the 5 per cent chi-square on the parameters it adds. Returns {width:
    (log-likelihood, parameters, admitted, the smallest nesting test's p)}."""
    from scipy.stats import chi2
    ll = {}
    for bw in BINS:
        M = Model(P, mask, bin_w=bw, fx="borrower")
        mu = M.expected(P, mask)
        y = P["y"][mask]
        ll[bw] = (float(np.sum(y * np.log(mu) - mu)), M.nb)
    out = {}
    for bw in BINS:
        ps = [float(chi2.sf(2.0 * (ll[f][0] - ll[bw][0]), ll[f][1] - ll[bw][1])) for f in BINS if f < bw and bw % f == 0]
        pmin = min(ps) if ps else 1.0
        out[bw] = (ll[bw][0], ll[bw][1], bool(pmin >= 0.05), pmin)
    return out


def fx_forms(W, P, mask, admitted, bins=(1, 3)):
    q = payout_rate(W)
    forms = {}
    for lag in admitted:
        grid = [(e, f, bw) for e in ("e12", "e24") for f in ("log", "simple") for bw in bins]
        if lag not in FULL_LAGS:
            grid = [("e12", "log", 3), ("e24", "simple", bins[0])]
        for ecol, form, bw in grid:
            mdl = Model(P, mask, bin_w=bw, fx="borrower", lag=lag, form=form, ecol=ecol)
            forms["lag %s, %s, %s, age bins %d" % (lag, ecol, form, bw)] = {
                b: book_rate(W, b, mdl.hazard27(W, b), q) for b in ("trade", "agri")}
    for y0 in (1, 2):
        mdl = Model(P, mask & (P["t"] >= 12 * y0), fx="borrower")
        forms["lag (6, 18), the fit from January %d" % (2019 + y0)] = {b: book_rate(W, b, mdl.hazard27(W, b), q)
                                                                       for b in ("trade", "agri")}
    return forms


def fx_refused(W, P, mask, lagtest, within=3.5):
    """The refused windows nearest the rule, with their figures (the blocks quote them)."""
    q = payout_rate(W)
    out = {}
    for lag, (d, ok) in sorted(lagtest.items(), key=lambda kv: -kv[1][0]):
        if not ok and d >= -within:
            mdl = Model(P, mask, fx="borrower", lag=lag)
            out[lag] = (d, {b: book_rate(W, b, mdl.hazard27(W, b), q) for b in ("trade", "agri")})
    return out


def young_forms(W, P, mask, bins=(1, 3)):
    q = payout_rate(W)
    forms = {}
    for bw in bins:
        for held in (7, (6, 7)):
            mdl = Model(P, mask, bin_w=bw, fx="borrower")
            forms["age bins %d, year %s" % (bw, held)] = {b: book_rate(W, b, mdl.hazard27(W, b, year_held=held), q)
                                                         for b in ("green", "online")}
    for bw in bins:
        for held in (7, (6, 7)):
            mm = mask & ((P["book"] <= 1) | (P["book"] >= 4))
            mdl = Model(P, mm, bin_w=bw, fx=None)
            forms["age bins %d, year %s, consumer books only" % (bw, held)] = {
                b: book_rate(W, b, mdl.hazard27(W, b, year_held=held), q) for b in ("green", "online")}
    for bw in bins:
        mdl = Model(P, mask, bin_w=bw, fx=None)
        forms["age bins %d, year 7, no dollar term" % bw] = {b: book_rate(W, b, mdl.hazard27(W, b), q)
                                                            for b in ("green", "online")}
    for y0 in (1, 2):
        mdl = Model(P, mask & (P["t"] >= 12 * y0), fx="borrower")
        forms["age bins 3, year 7, the fit from January %d" % (2019 + y0)] = {
            b: book_rate(W, b, mdl.hazard27(W, b), q) for b in ("green", "online")}
    return forms


def young_own_forms(W, P, mask, G):
    """Step 3's forms on each young book's own months over the bank-wide model's expected (G), each with its
    likelihood-ratio test against the bank-wide curve with the book's own level: a log-linear age tilt and a log-age
    tilt, a quadratic tilt (each extrapolated to the 2027 ages, and capped at the book's last observed age); the
    book's own observed over expected by twelve-month and by six-month age band, held; the bank curve raised to the
    book's own power, with and without its own level. A form is admitted where its test rejects the curve alone at
    5 per cent. Returns (admitted forms, refused {form: {book: (figure, p)}}, tests)."""
    from scipy.stats import chi2
    q = payout_rate(W)
    nb = G.nb
    ac = np.concatenate([[0.0], G.beta[len(BOOKS) + 2:len(BOOKS) + 1 + nb]])
    forms, refused, tests = {}, {}, {}
    for b in ("green", "online"):
        bi = BOOKS.index(b)
        msk = mask & (P["book"] == bi)
        E = G.expected(P, msk)
        y = P["y"][msk]
        a = P["age"][msk].astype(float)
        w = W[b]
        age27 = (np.arange(T_OBS, T_ALL)[None, :] - w["o"][:, None]).astype(float)
        a27 = np.clip(age27, 0, None)
        h = G.hazard27(W, b)
        amax = float(a.max())
        ac27 = np.minimum(a27, amax)
        d0 = np.log(y.sum() / E.sum())
        ll0 = float(np.sum(y * (np.log(E) + d0) - E * np.exp(d0)))

        def llx(eta):
            return float(np.sum(y * (np.log(E) + eta) - E * np.exp(eta)))
        res = {}
        X1 = np.stack([np.ones(len(a)), a], 1)
        d, g = poisson_fit(X1, y, np.log(E))
        res["own age tilt, extrapolated"] = (h * np.exp(d + g * age27), llx(d + g * a), 1)
        res["own age tilt, capped at the last observed age"] = (h * np.exp(d + g * ac27), llx(d + g * a), 1)
        la = np.log1p(a)
        dl2, gl2 = poisson_fit(np.stack([np.ones(len(a)), la], 1), y, np.log(E))
        res["own log-age tilt, extrapolated"] = (h * np.exp(dl2 + gl2 * np.log1p(a27)), llx(dl2 + gl2 * la), 1)
        res["own log-age tilt, capped at the last observed age"] = (h * np.exp(dl2 + gl2 * np.log1p(ac27)),
                                                                    llx(dl2 + gl2 * la), 1)
        d2, g2, k2 = poisson_fit(np.stack([np.ones(len(a)), a, a ** 2], 1), y, np.log(E))
        res["own quadratic age tilt, extrapolated"] = (h * np.exp(d2 + g2 * age27 + k2 * age27 ** 2),
                                                       llx(d2 + g2 * a + k2 * a ** 2), 2)
        res["own quadratic age tilt, capped at the last observed age"] = (h * np.exp(d2 + g2 * ac27 + k2 * ac27 ** 2),
                                                                          llx(d2 + g2 * a + k2 * a ** 2), 2)
        old = a >= 12
        oe_young = y[~old].sum() / E[~old].sum()
        oe_old = y[old].sum() / E[old].sum()
        r12 = np.where(old, oe_old, oe_young)
        res["own observed over expected by age band, held"] = (h * np.where(age27 >= 12, oe_old, oe_young),
                                                               llx(np.log(r12)), 1)
        band6 = np.minimum(a.astype(int) // 6, int(amax) // 6)
        oe6 = np.array([y[band6 == j].sum() / E[band6 == j].sum() for j in range(int(amax) // 6 + 1)])
        b27 = np.minimum(a27.astype(int) // 6, int(amax) // 6)
        res["own observed over expected by six-month age band, held"] = (h * oe6[b27], llx(np.log(oe6[band6])),
                                                                         len(oe6) - 1)
        z = ac[np.minimum(a.astype(int) // G.bin_w, nb - 1)]
        z27 = ac[np.minimum(a27.astype(int) // G.bin_w, nb - 1)]
        dl, gl = poisson_fit(np.stack([np.ones(len(z)), z], 1), y, np.log(E))
        res["own power on the bank curve and own level"] = (h * np.exp(dl + gl * z27), llx(dl + gl * z), 1)
        gg = np.linspace(-3.0, 3.0, 6001)
        llg = [float(np.sum(y * k * z - E * np.exp(k * z))) for k in gg]
        g1 = gg[int(np.argmax(llg))]
        res["own power on the bank curve"] = (h * np.exp(g1 * z27), llx(g1 * z), 1)
        tests[b] = dict(tilt=float(g), oe_old=float(oe_old), oe_young=float(oe_young), last_age=amax, forms={})
        for name, (hh, ll, df) in res.items():
            p = float(chi2.sf(max(2.0 * (ll - ll0), 0.0), df))
            r = book_rate(W, b, hh, q)
            tests[b]["forms"][name] = dict(rate=r, lr=2.0 * (ll - ll0), df=df, p=p, admitted=bool(p < 0.05))
            if p < 0.05:
                forms.setdefault(name, {})[b] = r
            else:
                refused.setdefault(name, {})[b] = (r, p)
        t = tests[b]["forms"]["own age tilt, extrapolated"]
        tests[b].update(lr=t["lr"], p=t["p"])
    # a form admitted on one book keeps the golden on the other (its family member is the other book's golden)
    return forms, refused, tests


def own_2026(W, b):
    """The book's own default rate over 2026 (the short route for every book): the loans performing at December 2025
    (on the books by then, and neither defaulted, paid out nor past their last instalment by its end) that defaulted
    in 2026, by their scheduled balance at December 2025 (the annuity at the book rate, as the ledger carries it)."""
    w = W[b]
    o, ex = w["o"], w["exit_t"]
    t83 = T_OBS - 13
    on = (o <= t83) & (ex > t83) & (o + TERM - 1 > t83)
    r = 0.089 / 12
    bal = w["amount"] * ((1 + r) ** TERM - (1 + r) ** np.clip(t83 - o + 1, 0, TERM)) / ((1 + r) ** TERM - 1)
    d26 = w["defaulted"] & (ex >= t83 + 1) & (ex < T_OBS)
    return 100.0 * float(np.sum(bal[on] * d26[on]) / max(np.sum(bal[on]), 1.0))


def falsify_fx(W, P, gold_model, book_model):
    """Importers over exporters, the trade books' 2022 default rate (after the 2021 fall in the dollar)."""
    msk = (P["book"] >= 2) & (P["book"] <= 3) & (P["t"] // 12 == 3)
    imp = msk & (P["e12"] < -0.4)
    exp_ = msk & (P["e12"] > 0.4)
    obs = (P["y"][imp].sum() / P["n"][imp].sum()) / (P["y"][exp_].sum() / P["n"][exp_].sum())

    def pred(model):
        ab = np.minimum(P["age"] // model.bin_w, model.nb - 1)
        out = []
        for s in (imp, exp_):
            xs = None
            if model.fx == "borrower":
                xs = P["e12"][s] * fx_delta(P["t"][s])
            elif model.fx == "book":
                xs = fx_delta(P["t"][s])
            X = model.design(P["book"][s], P["grade"][s], ab[s], P["t"][s] // 12, xs)
            out.append(np.sum(P["n"][s] * np.exp(X @ model.beta)) / P["n"][s].sum())
        return out[0] / out[1]
    return obs, pred(gold_model), pred(book_model)


# ---------------------------------------------------------------- the core

def core(seed=SEED):
    W = build_world(seed)
    P = panel(W)
    q = payout_rate(W)
    base = event_mask(P)
    G = Model(P, base, fx="borrower")
    truth = {b: book_rate(W, b, W[b]["h27"], PAYOUT) for b in BOOKS}
    lines = {b: line_of(W, b) for b in BOOKS}

    f1 = flood_forms(W, P, G)
    r1, fl = flood_routes(W, P, G)
    bintest = bin_test(P, base)
    bins = tuple(bw for bw, v in bintest.items() if v[2])
    assert 3 in bins, "the golden's three-month age grid is refused by the record"
    lagtest = fx_lag_test(P, base)
    admitted = [lag for lag, (d, ok) in lagtest.items() if ok]
    assert (6, 18) in admitted, "the golden's window is refused by the record"
    f2 = fx_forms(W, P, base, admitted, bins)
    f2_refused = fx_refused(W, P, base, lagtest)
    f3 = young_forms(W, P, base, bins)
    gold = dict(f1["smooth 3, ratio, from month 0"])
    gold.update(f2["lag (6, 18), e12, log, age bins 3"])
    gold.update(f3["age bins 3, year 7"])
    # the step 1 profile forms' Northern fade, back-tested on 2026 like every tail form
    On, En = fl["On"], fl["En"]
    profile_bt = {}
    for win in (1, 3, 5):
        k = np.ones(win) / win
        L = len(On)
        rn = np.convolve(On[:L - 12], k, "same") / np.convolve(En[:L - 12], k, "same") - 1.0
        for scale in ("ratio", "lsq"):
            for lo in (0, 3):
                m0 = 18 if lo == 0 else 24
                mm = np.arange(m0, L - 12)
                ok = rn[mm] > 0
                wt = En[mm][ok] if scale == "ratio" else np.ones(ok.sum())
                sl, ic = np.polyfit(mm[ok], np.log(rn[mm][ok]), 1, w=np.sqrt(wt))
                profile_bt["smooth %d, %s, from month %d" % (win, scale, lo)] = backtest(
                    On, En, lambda m, a=ic, b=sl: 1.0 + np.exp(a + b * m), L - 12)[0]
    assert all(abs(z) <= BACKTEST_Z for z in profile_bt.values()), profile_bt
    # the Northern tail's admitted forms and the young books' admitted own forms join their steps' batteries
    ft, ntest = north_tail(W, P, G, gold["east"])
    f1.update(ft)
    ntest["profile_backtest"] = profile_bt
    fo, y_refused, ytest = young_own_forms(W, P, base, G)
    for k, v in fo.items():
        f3[k] = {b: v.get(b, gold[b]) for b in ("green", "online")}

    # step 2's routes short of the borrower-level response
    Mb = Model(P, base, fx="book")
    Mn = Model(P, base, fx=None)
    s2_book = {b: book_rate(W, b, Mb.hazard27(W, b), q) for b in ("trade", "agri")}
    s2_none = {b: book_rate(W, b, Mn.hazard27(W, b), q) for b in ("trade", "agri")}
    # one-fact shortcut once the mechanism is named: an exporter flag (net share above zero) by book, linear
    W2 = {b: dict(W[b]) for b in BOOKS}
    for b in ("trade", "agri"):
        code = W[b]["ind"]
        ev = np.where(code == 1, 0.6, np.where(code == 2, -0.6, 0.0))
        W2[b]["e_obs12"] = ev
        W2[b]["e_obs24"] = ev
    P2 = panel(W2)
    Mflag = Model(P2, event_mask(P2), fx="borrower")
    s2_flag = {b: book_rate(W2, b, Mflag.hazard27(W2, b), q) for b in ("trade", "agri")}
    del P2, W2
    over_c = Model(P, base, fx="borrower")
    over_c.beta = over_c.beta.copy()
    over_c.beta[-1] *= 2.0
    s2_over = {b: book_rate(W, b, over_c.hazard27(W, b), q) for b in ("trade", "agri")}
    # one-fact for S1 once named ("the excess builds, then fades"): a peak read at the Eastern flood's own latest
    # month, a symmetric hump around it (rises eleven months, falls eleven)
    he = G.hazard27(W, "east")
    Oe, Ee = fl["Oe"], fl["Ee"]
    last = Oe[-3:].sum() / Ee[-3:].sum() - 1.0
    m27 = np.arange(T_OBS, T_ALL) - DIALS["east"]["event"]
    sym = last * np.clip(1.0 - np.abs(m27 - 10) / 11.0, 0, None)
    s1_fact = {"east": book_rate(W, "east", he * (1.0 + sym)[None, :], q), "north": r1["latest"]["north"]}

    s3_short = {b: own_2026(W, b) for b in ("green", "online")}
    direct = {b: own_2026(W, b) for b in BOOKS}
    # the rigorous standard route: one pooled hazard on book, grade, age and calendar year, every loan-month in,
    # 2026 conditions held, no flood profile and no exchange-rate term
    R = Model(P, np.ones(len(P["y"]), bool), fx=None)
    rigorous = {b: book_rate(W, b, R.hazard27(W, b), q) for b in BOOKS}

    def compose(s1=None, s2=None, s3=None):
        out = dict(gold)
        for part in (s1, s2, s3):
            if part:
                out.update(part)
        return out

    s1_lost = r1["step"]
    s2_lost = s2_book
    lattice = {"S1": compose(s1=s1_lost), "S2": compose(s2=s2_lost), "S1+S2": compose(s1=s1_lost, s2=s2_lost)}
    fam = {b: [] for b in BOOKS}
    for forms, bs in ((f1, ("east", "north")), (f2, ("trade", "agri")), (f3, ("green", "online"))):
        for v in forms.values():
            for b in bs:
                fam[b].append(v[b])
    members = {b: {"lines": [lines[b]], "truth": truth[b], "golden": gold[b], "family": fam[b],
                   "routes": {"direct": direct[b], "rigorous": rigorous[b]}} for b in BOOKS}

    run_routes = {
        # every correction the pack suggests at full strength: the Eastern excess on its own trend, a book-level
        # exchange-rate sensitivity, the seasoning curve
        "generous": compose(s1=r1["trend"], s2=s2_book),
        # calibrated end to end on the latest year (no file observes 2027): the pooled model scaled to 2026
        "calibrated": {b: rigorous[b] * (direct[b] / max(rigorous[b], 1e-9)) ** 0.5 for b in BOOKS},
        # every signal noticed and kept as a sensitivity: the pooled model central
        "hedge": dict(rigorous),
        # a filter where a model is needed: the floods and the exchange rate left out of fit and forecast
        "cutoff": compose(s1=r1["cut"], s2=s2_none),
    }
    # the structural routes one notch short, step by step and together (steps otherwise made)
    run_routes["hedge:one notch short, step 1 (flood as a level shift held at its latest level)"] = compose(s1=r1["latest"])
    run_routes["hedge:one notch short, step 2 (book-level exchange-rate sensitivity)"] = compose(s2=s2_book)
    run_routes["generous:one notch short on both hard steps"] = compose(s1=r1["latest"], s2=s2_book)
    run_routes["cutoff:each flood a step over all its months"] = compose(s1=r1["step"], s2=s2_book)
    run_routes["calibrated:the pooled model with the flood step and the book-level sensitivity"] = compose(
        s1=r1["step"], s2=s2_book, s3={b: rigorous[b] for b in ("green", "online")})

    figures = []
    keys = ["S1", "S2", "S1+S2"]
    step_of = {"east": "step1", "north": "step1", "trade": "step2", "agri": "step2", "green": "step3", "online": "step3"}
    route_fig = {"step1": s1_lost, "step2": s2_lost}
    for b in BOOKS:
        st = step_of[b]
        figures.append({"id": "pd_" + b, "step": st, "member": b})
    stumps = {
        "S1": {"axis": "when", "opens": "east",
               "said_out_loud": "after a flood the district's default rate keeps building for more than a year and "
                                "then fades, as the Northern district's 2023 flood shows month by month, so the "
                                "Eastern district's eleven months since its February 2026 flood are the rising part "
                                "of the same profile",
               "steps_left": 4, "precedents": ["L59", "L65", "L100"],
               "sides": {"over": compose(s1=r1["over"])},
               "one_fact_shortcut": {"members": compose(s1=s1_fact),
                                     "figures": {"pd_east": s1_fact["east"], "pd_north": s1_fact["north"]}}},
        "S2": {"axis": "who", "opens": "agri",
               "said_out_loud": "exporters default more after the dollar rises and importers less, each by its own "
                                "share of foreign-currency trade, so a book holding both responds to the 2026 rise "
                                "through each borrower's share and not through one book-wide sensitivity",
               "steps_left": 4, "precedents": ["L85", "L75", "L90"],
               "sides": {"over": compose(s2=s2_over)},
               "one_fact_shortcut": {"members": compose(s2=s2_flag),
                                     "figures": {"pd_trade": s2_flag["trade"], "pd_agri": s2_flag["agri"]}}},
    }
    steps = {"step1": {"title": "the 2027 default rate of the two district books", "stumps": ["S1"], "share": 27.5},
             "step2": {"title": "the 2027 default rate of the two business books", "stumps": ["S2"], "share": 27.5},
             "step3": {"title": "the 2027 default rate of the two young consumer books", "stumps": [], "share": 20.0}}
    obs, gpred, bpred = falsify_fx(W, P, G, Mb)
    falsification = {"check": "the trade books' 2022 default rate of importers (net foreign-currency share under "
                              "minus 0.4) over exporters (over 0.4), the year after the 2021 fall in the dollar",
                     "observes_target": False, "truth": obs, "golden": gpred,
                     "rivals": {"book-level exchange-rate sensitivity": bpred, "no exchange-rate term": 1.0}}
    spec = {"task": "task34", "rubric": "v6", "call": "lines", "profile": "each", "members": members,
            "stumps": stumps, "lattice": lattice, "figures": figures, "falsification": falsification,
            "run_routes": run_routes, "steps": steps}
    # a route that holds the Northern excess at 2026's level (refuted by 2026's own slope, ntest)
    run_routes["hedge:the Northern excess held at 2026's level"] = compose(s1={"north": ntest["holds"]["2026's level"]})
    return dict(lagtest=lagtest, bintest=bintest, f2_refused=f2_refused, y_refused=y_refused, spec=spec, W=W,
                ntest=ntest, ytest=ytest, truth=truth, lines=lines, gold=gold, f1=f1, f2=f2, f3=f3, r1=r1, fl=fl,
                s2_book=s2_book, s2_none=s2_none, s2_flag=s2_flag, s2_over=s2_over, s1_fact=s1_fact,
                s3_short=s3_short, direct=direct, rigorous=rigorous, q=q, G=G, fal=(obs, gpred, bpred))


def report(C):
    W, lines = C["W"], C["lines"]
    print("task34 architecture 2, seed %d; payout rate measured %.4f a month" % (SEED, C["q"]))
    print("truth over line:", "  ".join("%s %.3f" % (b, C["truth"][b] / lines[b]) for b in BOOKS))
    print("%-18s %8s %8s %8s %8s %8s  %s" % ("book", "line", "truth", "golden", "fam lo", "fam hi", "golden/line"))
    for b in BOOKS:
        fam = C["spec"]["members"][b]["family"]
        print("%-18s %8.3f %8.3f %8.3f %8.3f %8.3f  %.3f" % (TITLE[b], lines[b], C["truth"][b], C["gold"][b],
                                                           min(fam), max(fam), C["gold"][b] / lines[b]))
    perf = {b: int(W[b]["perf"].sum()) for b in BOOKS}
    balm = {b: float(W[b]["bal"].sum() / 1e6) for b in BOOKS}
    print("performing loans", perf)
    print("performing balance NZD m", {b: round(v, 1) for b, v in balm.items()})
    print("routes (per cent; over the line):")
    rows = [("S1 one notch short (latest level)", C["r1"]["latest"]), ("S1 step over all months", C["r1"]["step"]),
            ("S1 own trend", C["r1"]["trend"]), ("S1 floods cut", C["r1"]["cut"]), ("S1 over", C["r1"]["over"]),
            ("S1 one-fact", C["s1_fact"]), ("S2 book-level", C["s2_book"]), ("S2 none", C["s2_none"]),
            ("S2 flag", C["s2_flag"]), ("S2 over", C["s2_over"]), ("S3 own 2026", C["s3_short"]),
            ("direct (own 2026)", C["direct"]), ("rigorous", C["rigorous"])]
    for name, d in rows:
        print("  %-36s %s" % (name, "  ".join("%s %.3f (%.2f)" % (b, v, v / lines[b]) for b, v in d.items())))
    fl = C["fl"]
    print("Eastern flood O/E by month 0-10:", " ".join("%.2f" % (o / e) for o, e in zip(fl["Oe"], fl["Ee"])))
    print("Northern flood O/E by month 0-47 (3-month means):",
          " ".join("%.2f" % (fl["On"][i:i + 3].sum() / fl["En"][i:i + 3].sum()) for i in range(0, 48, 3)))
    print("Eastern scale on the Northern profile %.3f (world %.3f over %.3f)" % (fl["A"], DIALS["east"]["amp"],
                                                                                   DIALS["north"]["amp"]))
    print("falsification: observed %.3f golden %.3f book-level %.3f" % C["fal"])
    print("Northern half-life of the fading excess, months, by form:", " ".join("%.1f" % v for v in flood_forms.halves))
    print("exchange-rate coefficient fitted %.3f (world %.2f)" % (C["G"].beta[-1], FX_C))
    print("lag test (log-likelihood against the best; admitted):",
          "  ".join("%s %.1f %s" % (k, d, "in" if ok else "refused") for k, (d, ok) in C["lagtest"].items()))
    nt = C["ntest"]
    print("Northern 2026 quarters O/E %s; 2026's own slope %.4f a month (likelihood ratio %.1f, p %.2g)" % (
        " ".join("%.2f" % v for v in nt["quarters"]), nt["slope"], nt["slope_lr"], nt["slope_p"]))
    print("Northern floor of 0.30 against the free fit, likelihood ratio by peak month:",
          " ".join("%d %.1f" % (k, v) for k, v in nt["lr30"].items()))
    print("Northern flat holds (O/E; rate; over the line):", "  ".join(
        "%s %.3f %.3f (%.2f)" % (k, nt["levels"][k], v, v / lines["north"]) for k, v in nt["holds"].items()))
    print("Northern lowest quarterly O/E since the flood's third month %.3f" % nt["quarter_low"])
    print("Northern profile forms' 2026 back-test z:", " ".join("%.2f" % v for v in nt["profile_backtest"].values()))
    tb = nt["backtest"]
    print("Northern tail forms, 2026 back-test (fitted to December 2025): admitted | refused")
    for kind in ("decay", "floor", "fixed floor", "shape", "below base", "line", "hold"):
        ks = [k for k, v in tb.items() if v["kind"] == kind]
        ad = [k for k in ks if k not in nt["refused"]]
        rf = [k for k in ks if k in nt["refused"]]
        zs = [tb[k]["z"] for k in ks]
        print("  %-10s %2d forms, z %.2f to %.2f; admitted %d (%s); refused %d (%s)" % (
            kind, len(ks), min(zs), max(zs), len(ad),
            "%.3f to %.3f" % (min(tb[k]["rate"] for k in ad), max(tb[k]["rate"] for k in ad)) if ad else "-",
            len(rf), "%.3f to %.3f" % (min(tb[k]["rate"] for k in rf), max(tb[k]["rate"] for k in rf)) if rf else "-"))
    for k in sorted(nt["refused"]):
        if tb[k]["kind"] in ("shape", "line", "hold", "below base", "fixed floor") or "17" in k or "18" in k:
            print("    refused %-75s %.3f  %s" % (k, nt["refused"][k][0], nt["refused"][k][1]))
    tail = [v["north"] for k, v in C["f1"].items() if k.startswith("Northern")]
    print("Northern tail forms admitted: %d, %.3f to %.3f" % (len(tail), min(tail), max(tail)))
    print("age grids (log-likelihood; admitted; the nesting test's p):", "  ".join(
        "%d months %.1f %s p %.3g" % (k, v[0], "in" if v[2] else "refused", v[3]) for k, v in C["bintest"].items()))
    print("refused windows nearest the rule:", "  ".join(
        "%s %.2f (trade %.3f, agri %.3f)" % (k, d, v["trade"], v["agri"]) for k, (d, v) in C["f2_refused"].items()))
    for b, t in C["ytest"].items():
        print("%s own age tilt %.4f a month (likelihood ratio %.2f, p %.3f); own O/E ages 0-11 %.3f, 12 on %.3f; "
              "last observed age %d" % (TITLE[b], t["tilt"], t["lr"], t["p"], t["oe_young"], t["oe_old"], t["last_age"]))
        for k, v in t["forms"].items():
            print("  %-58s %.3f  LR %.2f on %d, p %.3f  %s" % (k, v["rate"], v["lr"], v["df"], v["p"],
                                                              "admitted" if v["admitted"] else "refused"))
    print("margins: room is the golden's distance to the line; spread the family's largest distance from the golden;"
          " range the family's highest less its lowest (the audit's spread)")
    for b in BOOKS:
        fam = C["spec"]["members"][b]["family"] + [C["gold"][b]]
        g = C["gold"][b]
        sp = max(abs(v - g) for v in fam)
        rg = max(fam) - min(fam)
        print("%-18s golden %.3f line %.3f room %.3f family %.3f to %.3f spread %.3f room/spread %.2f range %.3f "
              "room/range %.2f nearest %.3f" % (
                  TITLE[b], g, lines[b], abs(lines[b] - g), min(fam), max(fam), sp, abs(lines[b] - g) / sp, rg,
                  abs(lines[b] - g) / rg, min(abs(v - lines[b]) for v in fam)))
    gc = [C["gold"][b] > lines[b] for b in BOOKS]
    sc = [(C["s3_short"].get(b, C["gold"][b])) > lines[b] for b in BOOKS]
    print("step 3's short route alone (each young book's own 2026 rate, steps 1 and 2 golden): %s, the golden's %s: %s" % (
        [TITLE[b] for b, x in zip(BOOKS, sc) if x], [TITLE[b] for b, x in zip(BOOKS, gc) if x],
        "a wrong call" if sc != gc else "the golden's call"))
    for name in ("f1", "f2", "f3"):
        print("family %s: %d forms" % (name, len(C[name])))


if __name__ == "__main__":
    C = core()
    report(C)
    sys.exit(corelib.run(C["spec"]))
