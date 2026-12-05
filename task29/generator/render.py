"""Northmere Financial's systems rendered around core.build_world's arrays: the origination extract, the two loan
books, the Credit Hub's workflow log and rota, the investigations register, the introducer register, the branch
lookup and three working files nobody on the 2027 question needs. Every field the core does not hold (dates,
amounts, terms, incomes, ids, names) is drawn from its own random stream, so no core array moves; every field the
core does hold is written from it exactly."""
import datetime as dt
import math
import os
import sys

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import core  # noqa: E402

ORG = "Northmere Financial"
WIN0, WIN1 = dt.date(2024, 1, 1), dt.date(2025, 11, 30)
RELEASE = dt.date(2025, 3, 10)          # origination system release 7.4: channel prefix on ids, day-first dates
EXTRACT = dt.date(2026, 12, 31)         # the servicing and hub extracts' cut-off
MIGRATION = (dt.date(2024, 10, 14), dt.date(2024, 10, 20))   # servicing migration week, booking dates refilled
RESENT_MONTH = (2025, 6)                # one booking month's performance delivered twice
CH_NAME = ["BRANCH", "ONLINE", "BROKER", "COMPARISON", "MOTOR DEALER", "RETAIL PARTNER"]
PREFIX = ["BR", "ON", "BK", "CS", "MD", "RP"]
REG_PREFIX = ["BRK", "CMP", "DLR", "RTL"]
REG_TYPE = ["BROKER", "COMPARISON SITE", "MOTOR DEALER", "RETAIL PARTNER"]

FILES = {
    "apps": "applications_2024_2025.csv",
    "loans": "loan_accounts.csv",
    "starter": "starter_loans.csv",
    "hub": "hub_decisions.csv",
    "rota": "underwriter_rota.csv",
    "fraud": "fraud_investigations.csv",
    "intro": "introducer_register.csv",
    "branches": "branch_network.csv",
    "collections": "collections_contacts_2026.csv",
    "pricing": "pricing_grid_2024_2025.xlsx",
    "monitoring": "scorecard_monitoring_2026q3.xlsx",
}

# monthly seasonality of applications (January to December) and a trend for the remote channels
SEASON = np.array([0.86, 0.89, 1.00, 1.03, 1.06, 1.01, 0.95, 0.97, 1.04, 1.06, 1.09, 0.93])
TREND = np.array([-0.004, 0.017, 0.002, 0.013, -0.002, 0.001])      # per month, by channel
WEEKDAY = np.array([[1.10, 1.08, 1.06, 1.07, 1.12, 0.92, 0.38],    # branch (Monday first)
                    [1.00, 0.98, 0.97, 0.99, 0.94, 0.96, 1.05],    # online
                    [1.10, 1.09, 1.08, 1.06, 1.05, 0.55, 0.20],    # broker
                    [0.99, 0.98, 0.98, 0.99, 0.96, 0.98, 1.02],    # comparison
                    [0.95, 0.93, 0.96, 1.01, 1.12, 1.25, 0.55],    # motor
                    [0.88, 0.86, 0.90, 0.97, 1.10, 1.36, 0.93]])   # retail
HOURS = {0: (9, 18, 13.0, 2.4), 1: (0, 24, 19.5, 4.2), 2: (8, 19, 12.5, 2.6), 3: (0, 24, 20.0, 4.0),
         4: (9, 21, 15.5, 2.8), 5: (9, 21, 15.0, 3.0)}
TERMS = [[12, 18, 24, 36, 48], [12, 24, 36, 48, 60], [24, 36, 48, 60], [12, 24, 36, 48, 60], [36, 48, 60],
         [12, 18, 24, 36]]
SMALL_AMT = [(4200, 0.55), (5600, 0.50), (6100, 0.45), (5400, 0.50), (7400, 0.30), (3900, 0.55)]
BIG_AMT = [(14500, 0.35), (17500, 0.38), (19500, 0.40), (16500, 0.38), (22500, 0.35), (13500, 0.30)]


def rs(k):
    return np.random.default_rng([core.SEED, 7919, k])


def draw_cat(rng, probs, size):
    return core.draw_cat(rng, np.asarray(probs, float) / np.sum(probs), size)


# ------------------------------------------------------------------------------------------------- the pricing grid
def apr_of(score_floor, channel, when):
    """The 2024 and 2025 pricing grids: an annual rate by score band, with a channel loading; the April 2025 grid
    moved the two upper bands down a quarter point."""
    band = np.where(score_floor >= 680, 2, np.where(score_floor >= 620, 1, 0))
    base24 = np.array([25.99, 18.49, 12.99])
    base25 = np.array([25.99, 18.24, 12.74])
    load = np.array([0.00, -0.50, 1.00, -0.75, 0.50, 1.50])
    after = when >= np.datetime64("2025-04-01")
    return np.where(after, base25[band], base24[band]) + load[channel]


def amortise(amount, apr, term):
    r = apr / 1200.0
    return amount * r / (1.0 - (1.0 + r) ** (-term))


# ------------------------------------------------------------------------------------------------------- the world
class Pack(object):
    def __init__(self, W=None):
        self.W = core.build_world() if W is None else W
        W = self.W
        self.n = W["n"]
        self.days = np.arange(np.datetime64(WIN0), np.datetime64(WIN1) + 1)
        self._underwriters()
        self._dates()
        self._money()
        self._repeats()
        self._ids()
        self._hub()
        self._loans()

    # the Credit Hub's people: 64 underwriters; two ids were reissued after a leaver, one in each hub
    def _underwriters(self):
        W = self.W
        n_n, n_s = W["n_uw"]
        rng = rs(1)
        load, tau = W["load"], W["tau"]
        self.tenure = {u: (WIN0, WIN1) for u in range(n_n + n_s)}
        self.reissue = []
        for lo, hi in ((0, n_n), (n_n, n_n + n_s)):
            idx = np.arange(lo, hi)
            low = idx[np.argsort(load[idx])[:8]]
            best = None
            for i in range(len(low)):
                for j in range(i + 1, len(low)):
                    d = abs(tau[low[i]] - tau[low[j]])
                    if best is None or d < best[0]:
                        best = (d, low[i], low[j])
            a, b = int(best[1]), int(best[2])
            leave = WIN0 + dt.timedelta(days=int(rng.integers(300, 345)))
            start = leave + dt.timedelta(days=int(rng.integers(38, 61)))
            self.tenure[a] = (WIN0, leave)
            self.tenure[b] = (start, WIN1)
            self.reissue.append((a, b))
        nums = rng.choice(np.arange(1100, 9800), size=n_n + n_s, replace=False)
        self.uw_id = ["UW%04d" % x for x in nums]
        for a, b in self.reissue:
            self.uw_id[b] = self.uw_id[a]
        self.uw_start = {}
        for u in range(n_n + n_s):
            if self.tenure[u][0] > WIN0:
                self.uw_start[u] = self.tenure[u][0]
            else:
                self.uw_start[u] = WIN0 - dt.timedelta(days=int(rng.integers(120, 3600)))

    # received dates: seasonal, the remote channels growing, nothing tied to risk
    def _dates(self):
        W = self.W
        rng = rs(2)
        days = self.days
        mon = (days.astype("datetime64[M]").astype(int) % 12)
        midx = (days.astype("datetime64[M]") - np.datetime64("2024-01", "M")).astype(int)
        dow = (days.astype("datetime64[D]").astype(int) + 3) % 7      # 1970-01-01 was a Thursday
        ch = W["ch"]
        out = np.empty(self.n, dtype="datetime64[D]")
        uw = W["uw"]
        ref = W["isref"] & W["rec_pass"]
        for c in range(6):
            w = SEASON[mon] * np.exp(TREND[c] * midx) * WEEKDAY[c][dow]
            m = ch == c
            if core.REFER[c]:
                free = m & ~(ref & np.isin(uw, [u for pr in self.reissue for u in pr]))
            else:
                free = m
            k = int(free.sum())
            out[free] = days[draw_cat(rng, w, k)]
            for pr in self.reissue:
                for u in pr:
                    mm = m & ref & (uw == u)
                    if not mm.any():
                        continue
                    a, b = self.tenure[u]
                    ok = (days >= np.datetime64(a)) & (days <= np.datetime64(b) - 3)
                    ww = np.where(ok, w, 0.0)
                    out[mm] = days[draw_cat(rng, ww, int(mm.sum()))]
        # time of day: the channels open round the clock wrap their evening peak past midnight; the others draw
        # inside their opening hours, a draw outside them taken again
        lo, hi, mu, sd = zip(*[HOURS[c] for c in range(6)])
        mu, sd, lo, hi = np.array(mu)[ch], np.array(sd)[ch], np.array(lo)[ch], np.array(hi)[ch]
        h = rng.normal(mu, sd)
        open24 = (lo == 0) & (hi == 24)
        bad = ~open24 & ((h < lo) | (h >= hi))
        while bad.any():
            h[bad] = rng.normal(mu[bad], sd[bad])
            bad = ~open24 & ((h < lo) | (h >= hi))
        h = np.mod(h, 24.0)
        sec = np.minimum(np.floor(h * 3600.0), 86399).astype(int)
        self.recv = out.astype("datetime64[s]") + sec.astype("timedelta64[s]")

    # application numbers: one sequence across first applications and repeats, issued in time order with gaps;
    # the last digit's parity carries the world's random half, which the checks' split reads back
    def _ids(self):
        W = self.W
        rng = rs(3)
        t_all = np.concatenate([self.recv, self.r_recv])
        bit = np.concatenate([W["half"], W["phalf"]]).astype(np.int64)
        order = np.argsort(t_all, kind="stable")
        k = 520000 + np.cumsum(rng.integers(1, 5, len(t_all)))
        num = np.empty(len(t_all), np.int64)
        num[order] = 2 * k
        num = num + bit
        self.app_no = num[:self.n]
        self.r_no = num[self.n:]
        self.cust = 10_000_000 + rng.choice(89_999_990, size=self.n, replace=False)

    # requested amount and term, the quoted rate and instalment, income as evidenced and debt service
    def _money(self):
        W = self.W
        rng = rs(4)
        ch, big = W["ch"], W["big"]
        amt = np.zeros(self.n)
        term = np.zeros(self.n, int)
        for c in range(6):
            m = ch == c
            mb, ms = m & big, m & ~big
            med, s = BIG_AMT[c]
            a = 10000 + rng.lognormal(math.log(med - 10000), s + 0.55, int(mb.sum()))
            amt[mb] = np.minimum(a, 40000)
            med, s = SMALL_AMT[c]
            a = rng.lognormal(math.log(med), s, int(ms.sum()))
            amt[ms] = np.clip(a, 1000, 9975)
            opts = np.array(TERMS[c])
            pref = np.clip((np.log(amt[m]) - math.log(2500)) / (math.log(40000) - math.log(2500)), 0, 1)
            pos = np.clip(np.round(pref * (len(opts) - 1) + rng.normal(0, 0.9, int(m.sum()))), 0, len(opts) - 1)
            term[m] = opts[pos.astype(int)]
        step = np.where(amt >= 10000, 250, np.where(amt >= 3000, 100, 50))
        amt = np.floor(amt / step) * step
        amt = np.where(big, np.maximum(amt, 10000), np.minimum(amt, 9950))
        self.amount = amt
        self.term = term
        self.score_floor = np.floor(W["score"]).astype(int)
        self.apr = apr_of(self.score_floor, ch, self.recv.astype("datetime64[D]"))
        inst = amortise(amt, self.apr, term)
        inc = rng.lognormal(math.log(4350), 0.36, self.n)
        inc = np.maximum(inc, inst / (0.88 * W["dti_rec"]))
        # a soft lower tail: the few very small declared incomes sit just above CAD 1,200, spread, never stacked
        inc = 1200.0 + 250.0 * np.logaddexp(0.0, (inc - 1200.0) / 250.0)
        inc = np.round(inc)
        debt = np.round(W["dti_rec"] * inc, 2)
        # the recorded test recomputes on every row from the two shipped columns
        for _ in range(4):
            r = debt / inc
            bad_hi = W["rec_pass"] & (r > core.CAP)
            bad_lo = (~W["rec_pass"]) & (r <= core.CAP)
            if not (bad_hi.any() or bad_lo.any()):
                break
            debt = np.where(bad_hi, debt - 0.01, np.where(bad_lo, debt + 0.01, debt))
        self.inst = np.round(inst, 2)
        self.income = inc
        self.debt = np.round(debt, 2)

    # customers evidenced twice: the second reading, inside 120 days, through another source
    def _repeats(self):
        W = self.W
        rng = rs(5)
        ia, pb, gap = W["ia"], W["pb"], W["gap"]
        m = len(ia)
        t0 = self.recv[ia]
        left = (np.datetime64(WIN1) + 1 - t0.astype("datetime64[D]")).astype(int) - 1
        span = np.minimum(119, np.maximum(left, 0))
        dd = np.floor(rng.random(m) * (span + 1)).astype(int)
        secs = rng.integers(8 * 3600, 22 * 3600, m)
        self.r_recv = t0.astype("datetime64[D]").astype("datetime64[s]") + (dd * 86400 + secs).astype("timedelta64[s]")
        self.r_recv = np.maximum(self.r_recv, t0 + 600)
        lo_f, hi_f = W["types"][1]
        lo_d, hi_d = W["types"][2]
        lo_r, hi_r = W["types"][3]
        r_ch = np.where(pb == core.SRC_HUB, 1, np.where(pb < lo_f, 2, np.where(pb < hi_f, 3,
                        np.where(pb < hi_d, 4, 5))))
        self.r_ch = r_ch
        self.r_inc = np.round(self.income[ia] * np.exp(-gap))
        amt = self.amount[ia] * np.exp(rng.normal(0, 0.08, m))
        step = np.where(amt >= 10000, 250, np.where(amt >= 3000, 100, 50))
        amt = np.floor(amt / step) * step
        amt = np.where(self.amount[ia] >= 10000, np.clip(amt, 10000, 40000), np.clip(amt, 1000, 9950))
        self.r_amount = amt
        opts_term = self.term[ia].copy()
        for c in range(6):
            q = r_ch == c
            menu = np.array(TERMS[c])
            opts_term[q] = menu[np.abs(menu[None, :] - opts_term[q][:, None]).argmin(axis=1)]
        self.r_term = opts_term
        r_score = np.floor(W["score"][ia] + rng.normal(0, 5.0, m)).astype(int)
        self.r_score = r_score
        r_apr = apr_of(r_score, r_ch, self.r_recv.astype("datetime64[D]"))
        r_inst = amortise(amt, r_apr, opts_term)
        other = self.debt[ia] - self.inst[ia]
        self.r_debt = np.round(np.maximum(other, 0) * np.exp(rng.normal(0, 0.02, m)) + r_inst, 2)
        self.r_src = pb

    # the Credit Hub's workflow: allocation and decision times
    def _hub(self):
        W = self.W
        rng = rs(6)
        ref = W["isref"] & W["rec_pass"]
        self.ref_idx = np.flatnonzero(ref)
        k = len(self.ref_idx)
        alloc = self.recv[self.ref_idx] + (rng.gamma(2.0, 3.2, k) * 3600 + 600).astype("timedelta64[s]")
        dec = alloc + (rng.gamma(1.6, 9.0, k) * 3600 + 900).astype("timedelta64[s]")
        self.alloc = alloc
        self.decided = dec

    # booking dates, the standard book's month-end arrears and the starter book
    def _loans(self):
        W = self.W
        rng = rs(7)
        n = self.n
        booked = W["booked"]
        bdate = np.full(n, np.datetime64("NaT"), dtype="datetime64[D]")
        auto = booked & (W["band"] == 2)
        bdate[auto] = self.recv[auto].astype("datetime64[D]") + rng.integers(0, 4, int(auto.sum()))
        dec_d = np.full(n, np.datetime64("NaT"), dtype="datetime64[s]")
        dec_d[self.ref_idx] = self.decided
        appr = booked & W["approved"]
        bdate[appr] = dec_d[appr].astype("datetime64[D]") + rng.integers(0, 5, int(appr.sum()))
        self.bdate = bdate
        # instalments paid before default: the core's count for 0 to 5, a value from 6 to 8 for its last bin
        t = W["t"].copy()
        last = t == 6
        t[last] = 6 + draw_cat(rng, [0.45, 0.35, 0.20], int(last.sum()))
        self.t_paid = t
        bad = W["bad"]
        dpd = np.zeros((n, 12), np.int16)
        d1 = rng.integers(3, 29, n)
        months = np.arange(1, 13)[None, :]
        late = months - (t[:, None] + 1)
        bm = np.where(booked, bdate, np.datetime64("2024-01-01")).astype("datetime64[M]")
        mlen = np.stack([((bm + k + 1).astype("datetime64[D]") - (bm + k).astype("datetime64[D]")).astype(int)
                         for k in range(1, 13)], axis=1)            # the calendar length of each loan month
        grown = np.cumsum(mlen, axis=1) - mlen[:, :1]              # days added since the first late month
        first = np.clip(t + 1, 1, 12) - 1
        base = grown[np.arange(n), first]
        path = np.where(late >= 0, d1[:, None] + grown - base[:, None], 0)
        dpd[bad] = path[bad].astype(np.int16)
        good = booked & ~bad
        u = rng.random(n)
        ep = good & (u < 0.075)
        ep2 = good & (u >= 0.075) & (u < 0.100)
        when = rng.integers(1, 11, n)
        d0 = rng.integers(2, 28, n)
        rows = np.flatnonzero(ep)
        dpd[rows, when[rows] - 1] = d0[rows]
        rows = np.flatnonzero(ep2)
        dpd[rows, when[rows] - 1] = d0[rows]
        dpd[rows, np.minimum(when[rows], 11)] = d0[rows] + 30
        # prepaid or closed accounts carry no month-end figure after the payoff
        payoff = np.full(n, 99)
        pp = good & (rng.random(n) < 0.11)
        payoff[pp] = rng.integers(5, 13, int(pp.sum()))
        self.payoff = payoff
        self.dpd = dpd
        # starter loans
        cb = W["cb"]
        sb = np.full(n, np.datetime64("NaT"), dtype="datetime64[D]")
        sb[cb] = dec_d[cb].astype("datetime64[D]") + rng.integers(1, 11, int(cb.sum()))
        self.sbdate = sb
        self.s_amount = np.clip(np.floor(self.amount / 5.0 / 50.0) * 50.0, 500, 5000)
        self.s_weekly = np.round(amortise(self.s_amount, 29.9, 12) * 12 / 52, 2)


# ------------------------------------------------------------------------------------------------------ the writers
def _fmt_money(x):
    return np.char.mod("%.2f", x)


def _ts_iso(a):
    return np.datetime_as_string(a, unit="s").astype("U19")


def _release_dates(recv):
    """Day-first, minutes only after the March 2025 release; ISO with seconds before it."""
    iso = np.char.replace(_ts_iso(recv), "T", " ")
    d = recv.astype("datetime64[D]")
    after = d >= np.datetime64(RELEASE)
    s = np.datetime_as_string(recv, unit="m")
    dd = np.char.add(np.char.add(np.char.add(np.char.add(
        np.array([x[8:10] for x in s]), "/"), np.array([x[5:7] for x in s])), "/"), np.array([x[0:4] for x in s]))
    alt = np.char.add(np.char.add(dd, " "), np.array([x[11:16] for x in s]))
    return np.where(after, alt, iso)


def write_csv(path, df):
    df.to_csv(path, index=False, lineterminator="\r\n" if path.endswith("_cx.csv") else "\n")


def write_all(out, P=None, W=None):
    P = Pack(W) if P is None else P
    W = P.W
    os.makedirs(out, exist_ok=True)
    reg = introducer_register(P)
    apps = applications(P, reg)
    write_csv(os.path.join(out, FILES["apps"]), apps)
    write_csv(os.path.join(out, FILES["intro"]), reg["df"])
    write_csv(os.path.join(out, FILES["branches"]), P.branch_df)
    hub = hub_decisions(P)
    write_csv(os.path.join(out, FILES["hub"]), hub)
    write_csv(os.path.join(out, FILES["rota"]), rota(P))
    loans = loan_accounts(P)
    write_csv(os.path.join(out, FILES["loans"]), loans)
    write_csv(os.path.join(out, FILES["starter"]), starter_loans(P))
    write_csv(os.path.join(out, FILES["fraud"]), investigations(P))
    write_csv(os.path.join(out, FILES["collections"]), collections(P))
    return P


# ------------------------------------------------------------------------------------------- the introducer register
WORDS = ["Harbourline", "Prairie", "Maple", "Bluewater", "Cedar", "Northfield", "Kestrel", "Granite", "Riverbend",
         "Lakeshore", "Summit", "Fairhaven", "Oakridge", "Westgate", "Pinecrest", "Silverline", "Stonebridge",
         "Clearwater", "Highpoint", "Redfern", "Aspen", "Thornhill", "Brightwater", "Eastbrook", "Ironwood",
         "Larkspur", "Meadowvale", "Coldstream", "Bayview", "Elmhurst", "Foxglove", "Glenwood", "Hollins", "Juniper",
         "Kingsway", "Lindell", "Marlowe", "Netherby", "Orchard", "Parkdale", "Quarry", "Rosedale", "Sandford",
         "Tamarack", "Upland", "Valemount", "Willowdale", "Yardley", "Ashcombe", "Birchmount", "Carrick", "Dunmore",
         "Everton", "Fernleigh", "Galloway", "Hartwell", "Inglewood", "Jasper", "Kilbride", "Lochaber", "Moraine"]
SURN = ["MacLeod", "Tremblay", "Gagnon", "Bouchard", "Fraser", "Campbell", "Nguyen", "Singh", "Patel", "Chen",
        "Morrison", "Leblanc", "Fortin", "Kowalski", "Ross", "Doucet", "Pelletier", "Grewal", "Hughes", "Boyd",
        "Lavoie", "Cormier", "Sutherland", "Dhillon", "Wong", "Murray", "Paquette", "Robichaud", "Thibodeau", "Kerr"]
BROKER_FORMS = ["{w} Financial Services Inc.", "{w} Loan Brokers Ltd.", "{s} & Associates Financial", "{w} Credit Partners",
                "{s} Lending Solutions Inc.", "{w} Borrowing Centre", "{w} Finance Group Ltd.", "{s} Brokerage Inc.",
                "{w}-{w2} Financial", "{w} Consumer Finance Ltd."]
DEALER_FORMS = ["{w} Auto Sales", "{w} Motors Ltd.", "{s} Automotive", "{w} Pre-Owned Centre", "{w} Truck & Auto",
                "{w} Auto Group", "{s} Motor Sales Inc.", "{w} Car Centre"]
RETAIL_FORMS = ["{w} Home Furnishings", "{w} Appliance & Sleep", "{w} Electronics Ltd.", "{s} Furniture Co.",
                "{w} Mattress Gallery", "{w} Home & Patio", "{w} Music & Sound", "{s} Jewellers", "{w} Outdoor Power"]
FEEDS = ["Tallyrate", "Compareloft", "Quotehaven", "Rateglass"]
PROVS = ["ON", "QC", "BC", "AB", "MB", "SK", "NS", "NB", "NL", "PE"]
NORTH_P = {"ON": 0.48, "MB": 0.14, "SK": 0.08, "AB": 0.16, "BC": 0.14}
SOUTH_P = {"QC": 0.50, "NB": 0.16, "NS": 0.20, "PE": 0.04, "NL": 0.10}


def introducer_register(P):
    W = P.W
    rng = rs(8)
    rows = []
    idx_of = {}
    used = set()
    for k, (lo, hi) in enumerate(W["types"]):
        nums = rng.choice(np.arange(1000, 9999), size=hi - lo, replace=False)
        for j, src in enumerate(range(lo, hi)):
            if k == 0:
                form = BROKER_FORMS[int(rng.integers(len(BROKER_FORMS)))]
            elif k == 1:
                form = None
            elif k == 2:
                form = DEALER_FORMS[int(rng.integers(len(DEALER_FORMS)))]
            else:
                form = RETAIL_FORMS[int(rng.integers(len(RETAIL_FORMS)))]
            for _ in range(50):
                if form is None:
                    name = FEEDS[j]
                else:
                    name = form.format(w=WORDS[int(rng.integers(len(WORDS)))],
                                       w2=WORDS[int(rng.integers(len(WORDS)))],
                                       s=SURN[int(rng.integers(len(SURN)))])
                if name not in used:
                    break
            used.add(name)
            prov = PROVS[int(draw_cat(rng, [.36, .22, .12, .12, .05, .03, .04, .03, .02, .01], 1)[0])]
            onb = dt.date(2011, 1, 1) + dt.timedelta(days=int(rng.integers(0, 4500)))
            status = ["ACTIVE", "ACTIVE", "ACTIVE", "ACTIVE", "ACTIVE", "ACTIVE", "ACTIVE", "SUSPENDED",
                      "ACTIVE"][int(rng.integers(9))]
            iid = "%s-%04d" % (REG_PREFIX[k], nums[j])
            rows.append({"introducer_id": iid, "introducer_type": REG_TYPE[k], "legal_name": name,
                         "province": prov, "onboarded": onb.isoformat(), "status": status})
            idx_of[src] = iid
    df = pd.DataFrame(rows)
    df = df.sort_values("introducer_id", kind="stable").reset_index(drop=True)
    return {"df": df, "id_of": idx_of, "name_of": {r["introducer_id"]: r["legal_name"] for r in rows}}


def _keyed(name, rng):
    """The application screen's introducer name, keyed by hand."""
    r = rng.random()
    if r < 0.55:
        return name
    if r < 0.72:
        return name.upper()
    if r < 0.84:
        return name.replace(" Inc.", "").replace(" Ltd.", "").replace(" Co.", "")
    if r < 0.93:
        return name.replace("&", "and").replace(".", "")
    return name.replace("Financial", "Fin.").replace("Automotive", "Auto").replace("Furniture", "Furn.")


# ----------------------------------------------------------------------------------------------- the branch network
BRANCH_CITIES = {"ON": ["Hamilton", "London", "Windsor", "Sudbury", "Oshawa", "Kitchener", "Thunder Bay", "Barrie",
                        "Kingston", "Peterborough", "Sault Ste. Marie", "North Bay", "Brantford", "St. Catharines"],
                 "MB": ["Winnipeg Polo Park", "Winnipeg St. Vital", "Brandon", "Steinbach"],
                 "SK": ["Regina", "Saskatoon", "Prince Albert"],
                 "AB": ["Edmonton North", "Edmonton Mill Woods", "Red Deer", "Lethbridge", "Calgary Marlborough"],
                 "BC": ["Surrey", "Kamloops", "Prince George", "Nanaimo"],
                 "QC": ["Laval", "Longueuil", "Gatineau", "Sherbrooke", "Trois-Rivieres", "Saguenay",
                        "Levis", "Drummondville", "Quebec Charlesbourg"],
                 "NB": ["Moncton", "Saint John", "Fredericton", "Bathurst"],
                 "NS": ["Halifax", "Dartmouth", "Sydney", "Truro"],
                 "PE": ["Charlottetown"],
                 "NL": ["St. John's", "Corner Brook"]}


def _branches(P):
    rng = rs(9)
    rows = []
    nums = rng.choice(np.arange(100, 990), size=sum(len(v) for v in BRANCH_CITIES.values()), replace=False)
    k = 0
    for prov, cities in BRANCH_CITIES.items():
        hub = "WINNIPEG" if prov in NORTH_P else "MONCTON"
        for city in cities:
            rows.append({"branch_code": "B%03d" % nums[k], "branch_name": "Northmere %s" % city,
                         "province": prov, "credit_hub": hub,
                         "opened": (dt.date(1998, 1, 1) + dt.timedelta(days=int(rng.integers(0, 9000)))).isoformat()})
            k += 1
    return pd.DataFrame(rows)


# --------------------------------------------------------------------------------------------- the origination file
def applications(P, reg):
    W = P.W
    rng = rs(10)
    n = P.n
    ch = W["ch"]
    south = W["south"]
    # province from the hub region, branch from the province
    prov = np.empty(n, dtype="U2")
    for flag, pdist in ((False, NORTH_P), (True, SOUTH_P)):
        m = south == flag
        keys = list(pdist)
        prov[m] = np.array(keys)[draw_cat(rng, list(pdist.values()), int(m.sum()))]
    P.branch_df = _branches(P)
    br = np.full(n, "", dtype="U4")
    for pv in PROVS:
        m = (ch == 0) & (prov == pv)
        codes = P.branch_df.loc[P.branch_df.province == pv, "branch_code"].to_numpy()
        if m.any():
            wts = rng.uniform(0.5, 1.5, len(codes))
            br[m] = codes[draw_cat(rng, wts, int(m.sum()))]
    P.prov = prov
    P.branch = br
    src = W["src"]
    ev = np.where(src == core.SRC_HUB, "CREDIT HUB", np.where(src == core.SRC_BRANCH, "BRANCH", "INTRODUCER"))
    iid = np.array([reg["id_of"].get(int(s), "") for s in src])
    # comparison business evidenced by the hub still came through a site
    lo_f, hi_f = W["types"][1]
    m = (ch == 3) & (src == core.SRC_HUB)
    w_f = np.array([.20, .30, .30, .20])
    iid[m] = np.array([reg["id_of"][lo_f + k] for k in range(4)])[draw_cat(rng, w_f, int(m.sum()))]
    P.iid = iid
    nm = np.array([_keyed(reg["name_of"][x], rng) if x else "" for x in iid])
    band, rec_pass, isref = W["band"], W["rec_pass"], W["isref"]
    route = np.where(band == 0, "DECLINE SCORE",
                     np.where((band == 1) & ~core.REFER[ch], "DECLINE SCORE",
                              np.where(~rec_pass, "DECLINE AFFORDABILITY",
                                       np.where(band == 2, "AUTO APPROVE", "REFER CREDIT HUB"))))
    status = np.where(route == "AUTO APPROVE", "BOOKED",
                      np.where(route == "REFER CREDIT HUB",
                               np.where(W["approved"], "BOOKED", "DECLINED STARTER OFFERED"), "DECLINED"))
    kg = W["kg"]
    linked = np.where(kg == 0, 0, np.where(kg == 1, 1, np.where(kg == 2, 2 + (rng.random(n) < 0.35),
                                                               4 + np.minimum(rng.geometric(0.38, n) - 1, 9))))
    P.linked = linked
    d_after = P.recv.astype("datetime64[D]") >= np.datetime64(RELEASE)
    app_id = np.where(d_after, np.char.add(np.char.add(np.array(PREFIX)[ch], "-"), P.app_no.astype("U7")),
                      P.app_no.astype("U7"))
    df = pd.DataFrame({
        "application_id": app_id,
        "received": _release_dates(P.recv),
        "customer_id": np.char.add("C", P.cust.astype("U8")),
        "channel": np.array(CH_NAME)[ch],
        "introducer_id": iid,
        "introducer_name": nm,
        "branch_code": br,
        "province": prov,
        "credit_hub_region": np.where(south, "MONCTON", "WINNIPEG"),
        "application_score": P.score_floor,
        "requested_amount_cad": P.amount.astype(int),
        "term_months": P.term,
        "net_monthly_income_cad": P.income.astype(int),
        "income_evidenced_by": ev,
        "monthly_debt_service_cad": _fmt_money(P.debt),
        "linked_applications": linked,
        "decision_route": route,
        "final_status": status,
        "repeat_of": "",
    })
    df["_t"] = P.recv
    # the repeat applications inside 120 days, logged and closed undecided
    ia = W["ia"]
    r_after = P.r_recv.astype("datetime64[D]") >= np.datetime64(RELEASE)
    r_id = np.where(r_after, np.char.add(np.char.add(np.array(PREFIX)[P.r_ch], "-"), P.r_no.astype("U7")),
                    P.r_no.astype("U7"))
    r_iid = np.array([reg["id_of"].get(int(s), "") for s in P.r_src])
    m3 = (P.r_ch == 3) & (P.r_src == core.SRC_HUB)
    r_iid[m3] = np.array([reg["id_of"][lo_f + k] for k in range(4)])[draw_cat(rng, w_f, int(m3.sum()))]
    r_ev = np.where(P.r_src == core.SRC_HUB, "CREDIT HUB", "INTRODUCER")
    rep = pd.DataFrame({
        "application_id": r_id,
        "received": _release_dates(P.r_recv),
        "customer_id": np.char.add("C", P.cust[ia].astype("U8")),
        "channel": np.array(CH_NAME)[P.r_ch],
        "introducer_id": r_iid,
        "introducer_name": np.array([_keyed(reg["name_of"][x], rng) if x else "" for x in r_iid]),
        "branch_code": "",
        "province": prov[ia],
        "credit_hub_region": np.where(south[ia], "MONCTON", "WINNIPEG"),
        "application_score": P.r_score,
        "requested_amount_cad": P.r_amount.astype(int),
        "term_months": P.r_term,
        "net_monthly_income_cad": P.r_inc.astype(int),
        "income_evidenced_by": r_ev,
        "monthly_debt_service_cad": _fmt_money(P.r_debt),
        "linked_applications": np.minimum(linked[ia] + 1, 14),
        "decision_route": "REPEAT INSIDE 120 DAYS",
        "final_status": "CLOSED UNDECIDED",
        "repeat_of": P.app_no[ia].astype("U7"),
    })
    rep["_t"] = P.r_recv
    allr = pd.concat([df, rep], ignore_index=True)
    allr = allr.sort_values("_t", kind="stable").drop(columns="_t").reset_index(drop=True)
    return allr


# ----------------------------------------------------------------------------------------------- the Credit Hub log
def _utc(a):
    t = pd.Series(pd.to_datetime(a)).dt.tz_localize("America/Winnipeg", ambiguous=True, nonexistent="shift_forward")
    return t.dt.tz_convert("UTC").dt.strftime("%Y-%m-%d %H:%M:%S").to_numpy()


def hub_decisions(P):
    W = P.W
    idx = P.ref_idx
    uw = W["uw"][idx]
    df = pd.DataFrame({
        "application_ref": P.app_no[idx].astype("U7"),
        "credit_hub": np.where(W["uwhub"][uw] == 0, "WINNIPEG", "MONCTON"),
        "underwriter_id": np.array(P.uw_id)[uw],
        "allocated_utc": _utc(P.alloc),
        "decided_utc": _utc(P.decided),
        "decision": np.where(W["approved"][idx], "APPROVE", "DECLINE"),
        "starter_offer": np.where(W["approved"][idx], "", "Y"),
    })
    df["_t"] = P.alloc
    df = df.sort_values("_t", kind="stable").drop(columns="_t").reset_index(drop=True)
    return df


def rota(P):
    """Four-weekly rota periods: each underwriter's shift pattern, contracted, rostered and leave hours, with the
    person's start in the role. Contracts are full time (150 hours a period) or part time (120 or 90); referrals are
    allocated to whoever is rostered, so a person's rostered hours follow the referrals they decided at their own
    pace, and the hours not rostered go mostly to leave."""
    W = P.W
    rng = rs(11)
    n_n, n_s = W["n_uw"]
    nu_ = n_n + n_s
    starts = [WIN0 + dt.timedelta(days=28 * k) for k in range(26) if WIN0 + dt.timedelta(days=28 * k) <= WIN1]
    alloc_d = P.alloc.astype("datetime64[D]")
    uw = W["uw"][P.ref_idx]
    pattern = rng.choice(["EARLY", "DAY", "DAY", "LATE", "SPLIT"], size=nu_)
    cells = []
    for k, s in enumerate(starts):
        e = min(s + dt.timedelta(days=27), WIN1)
        inper = (alloc_d >= np.datetime64(s)) & (alloc_d <= np.datetime64(e))
        cnt = np.bincount(uw[inper], minlength=nu_)
        for u in range(nu_):
            a, b = P.tenure[u]
            if b < s or a > e:
                continue
            part = ((min(b, e) - max(a, s)).days + 1) / 28.0
            cells.append((u, k, s, e, part, int(cnt[u])))
    per = {}
    for u, k, s, e, part, c in cells:
        per.setdefault(u, []).append(c / max(part, 0.25))
    med = {u: float(np.median(v)) for u, v in per.items()}
    rank = {u: r for r, u in enumerate(sorted(med, key=lambda x: (med[x], x)))}
    contract, base = {}, {}
    for u in sorted(med):
        q = rank[u] / float(len(med))
        contract[u] = 150.0 if q >= 0.25 else (120.0 if q >= 0.08 else 90.0)
        base[u] = float(rng.uniform(0.85, 0.93))           # the share of contracted hours a person is rostered
    rows = []
    for u, k, s, e, part, c in cells:
        a, b = P.tenure[u]
        con = round(contract[u] * part, 1)
        busy = (c + 0.5) / (med[u] * part + 0.5)            # a busy period rosters more of the contract
        h = max(round(con * base[u] * busy ** 0.3 + float(rng.normal(0.0, 2.0)), 1), 0.0)
        gap_ = con - h
        leave = round(gap_ * float(rng.uniform(0.55, 1.0)), 1) if gap_ > 0 else 0.0
        rows.append({"credit_hub": "WINNIPEG" if u < n_n else "MONCTON", "underwriter_id": P.uw_id[u],
                     "in_role_since": P.uw_start[u].isoformat(), "period_start": max(a, s).isoformat(),
                     "period_end": min(b, e).isoformat(), "shift_pattern": pattern[u], "contracted_hours": con,
                     "hours_rostered": h, "hours_leave": leave})
    return pd.DataFrame(rows)


# ----------------------------------------------------------------------------------------------- the servicing book
def _bdate_str(d):
    s = np.datetime_as_string(d, unit="D").astype("U10")
    mig = (d >= np.datetime64(MIGRATION[0])) & (d <= np.datetime64(MIGRATION[1]))
    alt = np.char.replace(s, "-", "")
    return np.where(mig, alt, s)


def loan_accounts(P):
    W = P.W
    rng = rs(12)
    idx = np.flatnonzero(W["booked"])
    bd = P.bdate[idx]
    order = np.argsort(bd, kind="stable")
    idx, bd = idx[order], bd[order]
    k = len(idx)
    acct = 30_000_000 + np.cumsum(rng.integers(1, 9, k))
    P.acct_of = dict(zip(idx.tolist(), acct.tolist()))
    dpd = P.dpd[idx].astype(int)
    pay = P.payoff[idx]
    months = np.arange(1, 13)[None, :]
    closed = months > pay[:, None]
    cells = np.where(closed, "", dpd.astype("U4"))
    bad = W["bad"][idx]
    t = P.t_paid[idx]
    since = ((np.datetime64(EXTRACT) - bd).astype(int) / 30.44).astype(int)
    status = np.where(bad, np.where(since >= t + 7, "CHARGED OFF", "COLLECTIONS"),
                      np.where(pay < 99, "CLOSED PAID", np.where(since >= P.term[idx], "CLOSED PAID", "ACTIVE")))
    df = pd.DataFrame({
        "account_id": np.char.add("LN", acct.astype("U8")),
        "application_ref": P.app_no[idx].astype("U7"),
        "booking_date": _bdate_str(bd),
        "loan_amount_cad": P.amount[idx].astype(int),
        "term_months": P.term[idx],
        "annual_rate_pct": np.char.mod("%.2f", P.apr[idx]),
        "monthly_instalment_cad": _fmt_money(P.inst[idx]),
        "instalments_paid_before_default": np.where(bad, t.astype("U2"), ""),
    })
    for j in range(12):
        df["dpd_m%02d" % (j + 1)] = cells[:, j]
    df["status_at_extract"] = status
    ym = bd.astype("datetime64[M]")
    dup = ym == np.datetime64("%04d-%02d" % RESENT_MONTH, "M")
    df = pd.concat([df, df[dup]], ignore_index=True)
    return df


def starter_loans(P):
    W = P.W
    rng = rs(13)
    idx = np.flatnonzero(W["cb"])
    bd = P.sbdate[idx]
    order = np.argsort(bd, kind="stable")
    idx, bd = idx[order], bd[order]
    acct = 7_100_000 + np.cumsum(rng.integers(1, 12, len(idx)))
    return pd.DataFrame({
        "starter_account": np.char.add("SL", acct.astype("U7")),
        "application_ref": P.app_no[idx].astype("U7"),
        "booking_date": np.datetime_as_string(bd, unit="D"),
        "amount_cad": P.s_amount[idx].astype(int),
        "weekly_instalment_cad": _fmt_money(P.s_weekly[idx]),
        "term_weeks": 52,
        "arrears_2plus_ever": np.where(W["cb_arr"][idx], "Y", "N"),
        "default_12m": np.where(W["cb_bad"][idx], "Y", "N"),
    })


def investigations(P):
    W = P.W
    rng = rs(14)
    idx = np.flatnonzero(W["investigated"])
    t = P.t_paid[idx]
    bd = P.bdate[idx]
    dd = bd + ((t + 4) * 30.44).astype(int)
    opened = dd + rng.integers(1, 12, len(idx))
    opened = np.minimum(opened, np.datetime64(EXTRACT) - 2)
    dur = rng.integers(9, 110, len(idx))
    closed = np.minimum(opened + dur, np.datetime64(EXTRACT))
    early = (W["t"][idx] <= 1) & W["big"][idx]
    ring = W["kg"][idx] == 3
    trig = np.where(early & ring, "EARLY DEFAULT; LINKED APPLICATIONS", np.where(early, "EARLY DEFAULT",
                                                                                 "LINKED APPLICATIONS"))
    order = np.argsort(opened, kind="stable")
    idx, opened, closed, trig = idx[order], opened[order], closed[order], trig[order]
    nums = 40000 + np.cumsum(rng.integers(1, 4, len(idx)))
    yr = np.array([y[2:4] for y in np.datetime_as_string(opened, unit="Y")])
    case = np.char.add(np.char.add(np.char.add("FI", yr), "-"), nums.astype("U6"))
    return pd.DataFrame({
        "case_id": case,
        "account_id": np.char.add("LN", np.array([P.acct_of[i] for i in idx]).astype("U8")),
        "opened": np.datetime_as_string(opened, unit="D"),
        "trigger": trig,
        "outcome": np.where(W["confirmed"][idx], "CONFIRMED APPLICATION FRAUD", "NOT CONFIRMED"),
        "closed": np.datetime_as_string(closed, unit="D"),
    })


# ------------------------------------------------------------------------------------------- collections (unused)
def collections(P):
    """The collections dialler's contact attempts in 2026 on accounts thirty days or more behind; outcome by stage
    of arrears only."""
    W = P.W
    rng = rs(15)
    idx = np.flatnonzero(W["booked"])
    rows_acct, rows_day, rows_stage = [], [], []
    dpd = P.dpd[idx]
    bd = P.bdate[idx]
    for j in range(12):
        m = dpd[:, j] >= 30
        if not m.any():
            continue
        day = bd[m] + int(round(30.44 * (j + 1))) - rng.integers(0, 26, int(m.sum()))
        stage = np.minimum(dpd[m, j] // 30, 4)
        rows_acct.append(idx[m])
        rows_day.append(day)
        rows_stage.append(stage)
    acct = np.concatenate(rows_acct)
    day = np.concatenate(rows_day)
    stage = np.concatenate(rows_stage)
    keep = (day >= np.datetime64("2026-01-01")) & (day <= np.datetime64(EXTRACT)) & (rng.random(len(day)) < 0.35)
    acct, day, stage = acct[keep], day[keep], stage[keep]
    rep = rng.integers(1, 4, len(acct))
    acct, day, stage = np.repeat(acct, rep), np.repeat(day, rep), np.repeat(stage, rep)
    day = day + rng.integers(0, 6, len(acct))
    day = np.minimum(day, np.datetime64(EXTRACT))
    sec = rng.integers(8 * 3600 + 1800, 20 * 3600, len(acct))
    ts = day.astype("datetime64[s]") + sec.astype("timedelta64[s]")
    kinds = np.array(["CALL OUT", "CALL OUT", "CALL OUT", "SMS", "EMAIL", "LETTER"])
    kind = kinds[rng.integers(0, len(kinds), len(acct))]
    outs = np.array(["NO ANSWER", "VOICEMAIL LEFT", "RPC PROMISE TO PAY", "RPC PAYMENT ARRANGEMENT",
                     "RPC REFUSED", "THIRD PARTY", "SENT"])
    base = np.array([[.36, .22, .22, .08, .04, .08, 0], [.38, .22, .18, .10, .05, .07, 0],
                     [.40, .23, .14, .11, .06, .06, 0], [.43, .24, .10, .10, .08, .05, 0],
                     [.46, .25, .07, .08, .09, .05, 0]])
    o = np.empty(len(acct), dtype=outs.dtype)
    for s in range(5):
        m = stage == s
        o[m] = outs[draw_cat(rng, base[s], int(m.sum()))]
    o[np.isin(kind, ["SMS", "EMAIL", "LETTER"])] = "SENT"
    team = np.array(["EARLY STAGE", "EARLY STAGE", "MID STAGE", "LATE STAGE", "RECOVERIES"])[stage]
    order = np.argsort(ts, kind="stable")
    cid = 900000 + np.cumsum(rng.integers(1, 3, len(acct)))
    return pd.DataFrame({
        "contact_id": cid.astype("U7"),
        "account_id": np.char.add("LN", np.array([P.acct_of[i] for i in acct[order]]).astype("U8")),
        "contact_time": np.char.replace(_ts_iso(ts[order]), "T", " "),
        "contact_type": kind[order],
        "outcome": o[order],
        "team": team[order],
    })
