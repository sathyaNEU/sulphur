"""Murray Plains Bank's systems rendered around core.build_world's arrays: the servicing system's month-end tape, the
loan register, the payment exceptions ledger, the collateral system's valuation register, the collections and
recoveries database, treasury's variable-rate history, the licensed dwelling price index, the reference code table
and a broker commission extract nobody on the allowance question needs. Every field the core holds is written from
it exactly (to the cent, the day or two decimals of an instalment); every field it does not hold (identifiers, days of
the month, posting splits, names) is drawn from its own random stream, so no core array moves.

The world is run once under a line tracer that reads, at the moment each month's exits are taken, which loans leave
and why; nothing in the run is changed by it (checks.py rebuilds the world without the tracer and compares)."""
import datetime as dt
import inspect
import os
import sqlite3
import sys

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import core  # noqa: E402

ORG = "Murray Plains Bank"
T0, T = core.T0, core.T
MIGR_T = 7                                  # July 2022: the servicing platform migration
MIGR_DATE = np.datetime64("2022-07-01")
BASE_M = np.datetime64("2021-12", "M")      # t = 0
BOOK_CODE = ["OOV", "FHB", "CNL", "INV", "RLS", "EBL"]
BOOK_NAME = ["Variable owner-occupier", "First home", "Construction and land", "Investor", "Rural and lifestyle",
             "Eastlake legacy"]
PROD_CODE = ["SVP", "BVP", "IOP"]
PROD_NAME = ["Standard variable, principal and interest, payments in advance facility",
             "Basic variable, principal and interest",
             "Interest only five years, then principal and interest"]
CLASS_NAME = ["Metropolitan house", "Metropolitan unit", "Regional dwelling"]
STATUS_NEW = {"cur": "CURR", "arr": "ARRS", "dft": "DFLT", "out": "PDOF"}
STATUS_OLD = {"cur": "A", "arr": "B", "dft": "R", "out": "X"}
RATE_MONTHS = [t for t in range(1, T + 1) if core.RATE[t - T0] != core.RATE[t - 1 - T0]]   # the rate-change months

FILES = {
    "tape": "servicing_tape_2022_2026.csv",
    "register": "loan_register.csv",
    "ledger": "payment_exceptions_ledger.csv",
    "valuations": "valuation_register.csv",
    "recoveries": "collections_recoveries.db",
    "rates": "variable_rate_history.csv",
    "index": "dwelling_price_index.csv",
    "codes": "reference_codes.csv",
    "broker": "broker_commissions_2026.csv",
}


def rs(k):
    return np.random.default_rng([core.SEED, 7919, k])


# ----------------------------------------------------------------------------------------------------- the calendar
def mstart(t):
    return (BASE_M + np.asarray(t)).astype("datetime64[D]")


def mlen(t):
    t = np.asarray(t)
    return ((BASE_M + t + 1).astype("datetime64[D]") - mstart(t)).astype(int)


def mend(t):
    return mstart(t) + mlen(t) - 1


def month_of(d):
    """t of a datetime64[D] array"""
    return (d.astype("datetime64[M]") - BASE_M).astype(int)


def weekday(d):
    return (d.astype("datetime64[D]").view("int64") + 3) % 7      # Monday 0


def bday(d):
    """the business day a date falls to under the modified following convention: the next weekday, or the weekday
    before it where the next falls in another month"""
    d = d.astype("datetime64[D]")
    wd = weekday(d)
    m = d.astype("datetime64[M]")
    fwd = np.where(wd == 5, d + 2, np.where(wd == 6, d + 1, d))
    back = np.where(wd == 5, d - 1, np.where(wd == 6, d - 2, d))
    return np.where(fwd.astype("datetime64[M]") == m, fwd, back)


def spread_bday(t, day):
    """a business day of month t, spread evenly over the month's business days from a day drawn in 1 to 28
    (settlements and discharges fall on any business day)"""
    t = np.asarray(t)
    start = mstart(t)
    nbd = np.busday_count(start, start + mlen(t))
    return np.busday_offset(start, (np.asarray(day) - 1) * nbd // 28, roll="forward")


def add_bdays(d, k):
    """k business days after d (weekends skipped)"""
    d = d.astype("datetime64[D]").copy()
    k = np.broadcast_to(np.asarray(k), d.shape).copy()
    while (k > 0).any():
        d = np.where(k > 0, d + 1, d)
        wd = weekday(d)
        k = np.where((k > 0) & (wd < 5), k - 1, k)
    return d


def iso(d):
    return np.datetime_as_string(d.astype("datetime64[D]"), unit="D")


def dmy(d):
    s = iso(d)
    return np.char.add(np.char.add(np.char.add(np.char.add(np.char.ljust(np.array([x[8:10] for x in s]), 2), "/"),
                                               np.array([x[5:7] for x in s])), "/"), np.array([x[0:4] for x in s]))


MON = np.array(["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"])


def dmon(d):
    s = iso(d)
    mo = np.array([int(x[5:7]) for x in s]) - 1
    return np.char.add(np.char.add(np.char.add(np.char.add(np.array([x[8:10] for x in s]), "-"), MON[mo]), "-"),
                       np.array([x[0:4] for x in s]))


def luhn(nums):
    """the check digit of each integer in nums"""
    out = np.zeros(len(nums), int)
    for i, n in enumerate(nums):
        s, alt = 0, True
        for ch in reversed(str(int(n))):
            x = int(ch)
            if alt:
                x *= 2
                if x > 9:
                    x -= 9
            s += x
            alt = not alt
        out[i] = (10 - s % 10) % 10
    return out


def money(x):
    return np.round(np.asarray(x, float), 2)


# ------------------------------------------------------------------------------------- the world, with its exits
def world_with_exits():
    """core.build_world() run under a line tracer on its own frame: at the line where each month's exits are taken,
    the loans leaving and why are copied; nothing is written back"""
    code = core.build_world.__code__
    src, start = inspect.getsourcelines(core.build_world)
    target = [start + i for i, line in enumerate(src) if line.strip() == "gone = np.where(dflt | close)[0]"]
    assert len(target) == 1, "the exit line of core.build_world has moved"
    target = target[0]
    exits = []

    def local(frame, event, arg):
        if event == "line" and frame.f_lineno == target:
            f = frame.f_locals
            life, dflt, close = f["life"], f["dflt"], f["close"]
            exits.append((int(f["t"]), life[dflt].copy(), life[close].copy()))
        return local

    def glob(frame, event, arg):
        if event == "call" and frame.f_code is code:
            return local
        return None
    old = sys.gettrace()
    sys.settrace(glob)
    try:
        W = core.build_world()
    finally:
        sys.settrace(old)
    return W, exits


class Pack(object):
    """the world and every rendered key, date and draw the files share"""

    def __init__(self):
        W, exits = world_with_exits()
        self.W = W
        L = W.L
        self.nl = nl = len(L["book"])
        self.exit_t = np.full(nl, 999, int)
        self.exit_kind = np.zeros(nl, int)
        for t, dl, cl in exits:
            self.exit_t[dl], self.exit_kind[dl] = t, 1
            self.exit_t[cl], self.exit_kind[cl] = t, 2
        alive = W.life[W.life >= 0]
        assert ((self.exit_t < 999).sum() + len(alive)) == nl and (self.exit_t[alive] == 999).all()
        self.L = L
        self._ids()
        self._dates()
        self._valuations()

    # identifiers -----------------------------------------------------------------------------------------------
    def _ids(self):
        L, nl = self.L, self.nl
        rng = rs(1)
        est = L["book"] == 5
        key = rng.random(nl)
        order = np.lexsort((key, L["o"]))                     # by origination, ties at random
        mpb = order[~est[order]]
        seq = 20117000 + np.cumsum(rng.integers(3, 61, len(mpb)))
        ids = np.empty(nl, object)
        ids[mpb] = [("%d%d" % (s, c)) for s, c in zip(seq, luhn(seq))]
        eb = order[est[order]]
        rng2 = rs(2)
        old = 100400 + np.cumsum(rng2.integers(2, 31, len(eb)))
        self.ebs = np.full(nl, "", object)
        self.ebs[eb] = ["EB%06d" % s for s in old]
        seq2 = 61850000 + np.cumsum(rng2.integers(1, 9, len(eb)))
        ids[eb] = [("%d%d" % (s, c)) for s, c in zip(seq2, luhn(seq2))]
        self.ids = ids.astype(str)
        assert len(set(self.ids)) == nl
        rng3 = rs(3)
        sec = rng3.choice(np.arange(1000000, 9999999), size=nl, replace=False)
        self.sec = np.array(["P%07d" % s for s in sec])

    def shown_id(self, lives, t_or_dates, by_date=False):
        """the identifier a system shows for each life at a month (or posting date): Eastlake loans carried their
        building-society account numbers until the July 2022 migration"""
        if by_date:
            before = np.asarray(t_or_dates).astype("datetime64[D]") < MIGR_DATE
        else:
            before = np.asarray(t_or_dates) < MIGR_T
        old = self.ebs[lives]
        return np.where(before & (old != ""), old, self.ids[lives])

    # dates -----------------------------------------------------------------------------------------------------
    def _dates(self):
        L, nl = self.L, self.nl
        rng = rs(4)
        o = L["o"]
        day = rng.integers(1, 29, nl)
        self.orig_date = spread_bday(o, day)
        dd = (self.orig_date - mstart(o)).astype(int) + 1
        self.due_day = np.minimum(dd, 28)
        io = L["typ"] == 2
        exp = mstart(L["ioend"].clip(-400, 400)) + np.minimum(dd, mlen(L["ioend"].clip(-400, 400))) - 1
        self.io_expiry = np.where(io, exp, np.datetime64("NaT"))
        et = np.where(self.exit_t < 999, self.exit_t, 0)
        cday = spread_bday(et, rng.integers(1, 29, nl))
        # a discharge falls after the loan's own settlement when both are in one month
        cday = np.where((et == o) & (cday <= self.orig_date), mend(et), cday)
        self.close_date = np.where(self.exit_kind == 2, cday,
                                   np.where(self.exit_kind == 1, mend(et), np.datetime64("NaT")))
        u = rng.random(nl)
        refi = (L["typ"] == 2) & (self.exit_t >= core.REFI_FROM) & (self.exit_t <= core.REFI_TO)
        self.close_reason = np.where(self.exit_kind == 1, "Transferred to recoveries",
                                     np.where(self.exit_kind == 2,
                                              np.where(u < np.where(refi, 0.86, np.where(L["book"] == 2, 0.25, 0.55)),
                                                       "Discharged - refinanced", "Discharged - repaid"), ""))

    def due_date(self, lives, t):
        return bday(mstart(t) + self.due_day[lives] - 1)

    # valuations --------------------------------------------------------------------------------------------------
    def _valuations(self):
        """every valuation event, origination valuations and the revaluations, with its rendered date and value"""
        L, W, nl = self.L, self.W, self.nl
        rng = rs(7)
        o = L["o"]
        od = (self.orig_date - mstart(o)).astype(int) + 1
        vday = mstart(o) + np.floor(rng.random(nl) * od).astype(int)
        P = W.pairs
        pl = P[:, 0].astype(int)
        pt = P[:, 3].astype(int)
        pday = bday(mstart(pt) + rng.integers(0, 28, len(pt)))
        life = np.r_[np.arange(nl), pl]
        tt = np.r_[o, pt]
        date = np.r_[vday, pday]
        val = np.r_[L["v0"], P[:, 4]]
        val = np.where(val >= 2e6, np.round(val / 5000.0) * 5000.0, np.round(val / 1000.0) * 1000.0)
        first = np.r_[np.ones(nl, bool), np.zeros(len(pl), bool)]
        # each revaluation's previous value is the rendered value of the event before it
        self.val = pd.DataFrame({"life": life, "t": tt, "date": date, "value": val, "first": first})
        self.val = self.val.sort_values(["life", "t", "first"], ascending=[True, True, False], kind="stable")
        self.val = self.val.reset_index(drop=True)
        lv = self.val.groupby("life").tail(1)
        self.last_val_t = np.zeros(nl, int)
        self.last_val_v = np.zeros(nl)
        self.last_val_t[lv["life"].values] = lv["t"].values
        self.last_val_v[lv["life"].values] = lv["value"].values
        assert np.array_equal(self.last_val_t, L["tval"])


# ------------------------------------------------------------------------------------------------- the servicing tape
def instalment(L0, typ, ioend, t):
    r = core.RATE[np.asarray(t) - T0]
    io_now = (typ == 2) & (np.asarray(t) < ioend)
    return np.where(io_now, L0 * r / 1200.0, L0 * core.pmt(r))


def instruction(inst, typ, gain):
    """the repayment instruction on file: the instalment, raised on the standard variable product by the months of
    instalment the borrower's standing payment adds"""
    return np.where(typ == 0, inst * (1.0 + gain), inst)


def gain_of(P, lives, t):
    L = P.L
    kg = core.keep_gain(L["o"][lives], t) if np.isscalar(t) else None
    return np.where(L["typ"][lives] == 0, L["vol"][lives] + np.where(L["keep"][lives], kg, 0.0), 0.0)


def dpd_label(b):
    k = np.where(b >= 0, 0, np.minimum(np.ceil(-b - 1e-9), 4)).astype(int)
    k = np.where(b <= -3.0 + 1e-9, 4, np.minimum(k, 3))
    return np.array(["0", "1-30", "31-60", "61-90", "90+"])[k]


def tape_rows(P):
    """every row the servicing system wrote at each month end from December 2021, with the second row a mid-month
    rate change left for some loans"""
    W, L = P.W, P.L
    rng = rs(5)
    rng_s = rs(13)
    parts = []
    rate_day = {}
    rr = rs(14)
    for t in RATE_MONTHS:
        d0 = mstart(t) + int(rr.integers(2, 17))
        rate_day[t] = bday(np.array([d0]))[0]
    P.rate_day = rate_day
    prev_b = None
    for t in range(0, T + 1):
        lf = W.LIFE[t]
        slots = np.where(lf >= 0)[0]
        lives = lf[slots]
        ev = W.EV[t][slots]
        b = W.B[t][slots].astype(float)
        g = W.GAIN[t][slots].astype(float)
        assert np.allclose(g, gain_of(P, lives, t), atol=1e-5)
        newl = np.where(L["o"] == t)[0]                       # loans settled this month: first instalment next month
        lives_all = np.r_[lives, newl]
        b_all = np.r_[b, np.zeros(len(newl))]
        ev_all = np.r_[ev, np.zeros(len(newl), int)]
        g_all = np.r_[g, gain_of(P, newl, t)]
        L0, typ, o, ioend = L["L0"][lives_all], L["typ"][lives_all], L["o"][lives_all], L["ioend"][lives_all]
        bal = core.bal_of(L0, typ, o, ioend, t)
        inst = instalment(L0, typ, ioend, t)
        instr = instruction(inst, typ, g_all)
        out = ev_all == 2
        adv = np.where(out, 0.0, np.maximum(b_all, 0.0))
        arr = np.where(out, 0.0, np.maximum(-b_all, 0.0) * inst)
        bal = np.where(out, 0.0, bal)
        stt = np.where(ev_all == 2, "out", np.where(ev_all == 1, "dft", np.where(b_all < 0, "arr", "cur")))
        code = np.vectorize((STATUS_OLD if t < MIGR_T else STATUS_NEW).get)(stt)
        dpd = np.where(out, "0", dpd_label(b_all))
        df = pd.DataFrame({"life": lives_all, "t": t, "bal": money(bal), "rate": core.RATE[t - T0], "inst": money(inst),
                           "instr": money(instr), "adv": np.round(adv, 2), "arr": money(arr), "dpd": dpd,
                           "status": code, "interim": False})
        if t in RATE_MONTHS:
            # the rate change processed mid-month wrote a row for some loans before the month's instalment fell due
            old = np.isin(lives_all, prev_b[0]) & (L["o"][lives_all] < t)
            pick = old & (rng.random(len(lives_all)) < 0.18)
            pl = lives_all[pick]
            pb = pd.Series(prev_b[1], index=prev_b[0]).reindex(pl).values
            inst_i = instalment(L["L0"][pl], L["typ"][pl], L["ioend"][pl], t)
            instr_i = instruction(inst_i, L["typ"][pl], gain_of(P, pl, t))
            stt_i = np.where(pb < 0, "arr", "cur")
            di = pd.DataFrame({"life": pl, "t": t, "bal": money(core.bal_of(L["L0"][pl], L["typ"][pl], L["o"][pl],
                                                                             L["ioend"][pl], t - 1)),
                               "rate": core.RATE[t - T0], "inst": money(inst_i), "instr": money(instr_i),
                               "adv": np.round(np.maximum(pb, 0.0), 2), "arr": money(np.maximum(-pb, 0.0) * inst_i),
                               "dpd": dpd_label(pb),
                               "status": np.vectorize((STATUS_OLD if t < MIGR_T else STATUS_NEW).get)(stt_i),
                               "interim": True})
            df = pd.concat([df, di], ignore_index=True)
        df["id"] = P.shown_id(df["life"].values, np.full(len(df), t))
        df = df.sort_values(["id", "interim"], ascending=[True, False], kind="stable").reset_index(drop=True)
        # processing stamps: the month-end batch in loan order, the mid-month rows on the rate change's own day
        me = df["interim"].values == False  # noqa: E712
        stamp = np.empty(len(df), "datetime64[s]")
        n1 = int(me.sum())
        secs = 21 * 3600 + 40 * 60 + np.floor(np.cumsum(rng_s.exponential(0.28, n1))).astype(int)
        stamp[me] = mend(t).astype("datetime64[s]") + secs
        if (~me).any():
            n2 = int((~me).sum())
            secs2 = 5 * 3600 + 10 * 60 + np.floor(np.cumsum(rng_s.exponential(0.35, n2))).astype(int)
            stamp[~me] = rate_day[t].astype("datetime64[s]") + secs2
        df["stamp"] = stamp
        df = df.sort_values(["id", "stamp"], kind="stable").reset_index(drop=True)
        stay = ev_all == 0                                    # loans still on the book after this month end
        prev_b = (lives_all[stay], b_all[stay])
        parts.append(df)
    return pd.concat(parts, ignore_index=True)


def write_tape(P, path):
    df = tape_rows(P)
    P.tape = df
    t = df["t"].values
    me = mend(t)
    date = np.where(t < MIGR_T, dmy(me), iso(me))
    stamp = np.char.replace(np.datetime_as_string(df["stamp"].values, unit="s"), "T", " ")
    rate = np.array(["%g" % x for x in core.RATE[np.arange(0, T + 1) - T0]])[t]
    L = P.L
    lv = df["life"].values
    out = pd.DataFrame({
        "loan_id": df["id"].values,
        "month_end": date,
        "book_cd": np.array(BOOK_CODE)[L["book"][lv]],
        "product_cd": np.array(PROD_CODE)[L["typ"][lv]],
        "sched_balance": np.char.mod("%.2f", df["bal"].values),
        "int_rate_pct": rate,
        "instalment_due": np.char.mod("%.2f", df["inst"].values),
        "repayment_instruction": np.char.mod("%.2f", df["instr"].values),
        "instalments_in_advance": np.char.mod("%.2f", df["adv"].values),
        "arrears_amt": np.char.mod("%.2f", df["arr"].values),
        "dpd_band": df["dpd"].values,
        "status_cd": df["status"].values,
        "processed_at": stamp,
    })
    out.to_csv(path, index=False)
    return out


# ------------------------------------------------------------------------------------------------- the loan register
def write_register(P, path):
    L = P.L
    order = np.argsort(P.ids, kind="stable")
    io = L["typ"] == 2
    exp = np.where(io, iso(np.where(io, P.io_expiry, np.datetime64("2000-01-01"))), "")
    cl = P.exit_kind > 0
    cld = np.where(cl, iso(np.where(cl, P.close_date, np.datetime64("2000-01-01"))), "")
    df = pd.DataFrame({
        "loan_id": P.ids,
        "former_loan_id": P.ebs,
        "book_cd": np.array(BOOK_CODE)[L["book"]],
        "product_cd": np.array(PROD_CODE)[L["typ"]],
        "settlement_date": iso(P.orig_date),
        "original_amount": np.char.mod("%.2f", money(L["L0"])),
        "credit_grade": L["grade"].astype(int),
        "security_id": P.sec,
        "security_class": np.array(CLASS_NAME)[L["pcl"]],
        "io_expiry_date": exp,
        "closed_date": cld,
        "closure_reason": P.close_reason,
    }).iloc[order]
    df.to_csv(path, index=False)
    return df


# ----------------------------------------------------------------------------------------------- the payment ledger
def ledger_rows(P):
    """every exception to a cleared scheduled debit from 1 December 2021: dishonours and re-presentments, unpaid
    instalments where no debit authority stands, arrangement payments while in arrears, redraws of payments in
    advance, discharges, and the reversals of postings made in error"""
    W, L = P.W, P.L
    rng = rs(6)
    rows = []                                                # (key, life, value_date, post_date, code, amount, ref_key)
    key = [0]

    def add(life, vdate, code, amount, pdelay, ref=None):
        n = len(life)
        k = np.arange(key[0], key[0] + n)
        key[0] += n
        pdate = add_bdays(vdate, pdelay)
        rows.append(pd.DataFrame({"key": k, "life": life, "vdate": vdate, "pdate": pdate, "code": code,
                                  "amount": money(amount), "ref": -1 if ref is None else ref}))
        return k
    spell_kind = {}
    for t in range(0, T + 1):
        lf = W.LIFE[t]
        slots = np.where(lf >= 0)[0]
        lives = lf[slots]
        stp = W.STP[t][slots]
        pre_s = W.PRE_S[t][slots] if t > 0 else np.zeros(len(slots), bool)
        pre_b = W.PRE_B[t][slots].astype(float)
        b = W.B[t][slots].astype(float)
        g = W.GAIN[t][slots].astype(float)
        red = W.RED[t][slots]
        ev = W.EV[t][slots]
        L0, typ, ioend = L["L0"][lives], L["typ"][lives], L["ioend"][lives]
        inst_raw = instalment(L0, typ, ioend, t)
        inst = money(inst_raw)
        instr = money(instruction(inst_raw, typ, g))
        due = P.due_date(lives, t)
        # stopped months: a spell keeps one form, a dishonoured debit or no debit authority at all
        start = stp & ~pre_s
        u = rng.random(len(lives))
        for i in np.where(start)[0]:
            spell_kind[int(lives[i])] = 1 if u[i] < 0.12 else 0
        kind = np.array([spell_kind.get(int(x), 0) for x in lives[stp]])
        sl = lives[stp]
        dd = kind == 0
        k1 = add(sl[dd], due[stp][dd], "DDD", instr[stp][dd], rng.integers(1, 3, int(dd.sum())))
        rep = rng.random(len(k1)) < 0.55
        add(sl[dd][rep], add_bdays(due[stp][dd][rep], 5), "RPD", instr[stp][dd][rep],
            rng.integers(1, 3, int(rep.sum())), ref=k1[rep])
        add(sl[~dd], due[stp][~dd], "MIS", inst[stp][~dd], np.zeros(int((~dd).sum()), int))
        # a technical dishonour in a paying month, re-presented and cleared inside the month
        pay = ~stp & (ev == 0) & (P.due_day[lives] <= 20)
        tech = pay & (rng.random(len(lives)) < 0.00004)
        k2 = add(lives[tech], due[tech], "DDD", instr[tech], rng.integers(1, 3, int(tech.sum())))
        add(lives[tech], add_bdays(due[tech], rng.integers(3, 6, int(tech.sum()))), "RPC", instr[tech],
            rng.integers(1, 3, int(tech.sum())), ref=k2)
        # arrangement payments: half an instalment a month on top of the instalment while arrears remain
        beh = ~stp & (pre_b < 0)
        amt = np.minimum(0.5, -pre_b[beh]) * inst[beh]
        vd = np.minimum(due[beh] + rng.integers(0, 4, int(beh.sum())), mend(t))
        add(lives[beh], bday(vd), "ARP", amt, rng.integers(0, 2, int(beh.sum())))
        # redraws of payments in advance
        if red.any():
            assert (b[red] < core.CAP - 1e-6).all()
            amt = (pre_b[red] + g[red] - b[red]) * inst[red]
            vd = bday(mstart(t) + rng.integers(0, mlen(t), int(red.sum())))
            err = rng.random(int(red.sum())) < 0.025
            if err.any():
                wrong = np.where(rng.random(int(err.sum())) < 0.5, amt[err] * 10.0, np.round(amt[err] * 1.09, -1))
                kw = add(lives[red][err], vd[err], "RDW", wrong, np.zeros(int(err.sum()), int))
                add(lives[red][err], vd[err], "REV", wrong, np.ones(int(err.sum()), int), ref=kw)
            add(lives[red], vd, "RDW", amt, np.where(err, 1, 0))
        # discharges
        out = ev == 2
        if out.any():
            bal = money(core.bal_of(L0[out], typ[out], L["o"][lives[out]], ioend[out], t))
            amt = bal - np.maximum(b[out], 0.0) * inst[out] + np.maximum(-b[out], 0.0) * inst[out]
            add(lives[out], P.close_date[lives[out]], "PYO", amt, np.zeros(int(out.sum()), int))
    df = pd.concat(rows, ignore_index=True)
    # a dishonour file loaded twice on some days: the repeated postings were reversed
    ddd = np.where(df["code"].values == "DDD")[0]
    dup = ddd[rng.random(len(ddd)) < 0.008]
    if len(dup):
        dd = df.iloc[dup].copy()
        dd["key"] = np.arange(key[0], key[0] + len(dd))
        key[0] += len(dd)
        rv = dd.copy()
        rv["key"] = np.arange(key[0], key[0] + len(rv))
        key[0] += len(rv)
        rv["code"] = "REV"
        rv["ref"] = dd["key"].values
        rv["pdate"] = add_bdays(dd["pdate"].values.astype("datetime64[D]"), rng.integers(1, 4, len(dd)))
        df = pd.concat([df, dd, rv], ignore_index=True)
    return df


def write_ledger(P, path):
    df = ledger_rows(P)
    rng = rs(15)
    code_rank = {"DDD": 0, "MIS": 1, "RPD": 2, "RPC": 3, "ARP": 4, "RDW": 5, "REV": 6, "PYO": 7}
    df["rank"] = df["code"].map(code_rank)
    df["acct"] = P.shown_id(df["life"].values, df["pdate"].values, by_date=True)
    df = df.sort_values(["pdate", "vdate", "acct", "rank", "key"], kind="stable").reset_index(drop=True)
    txn = 7104000 + np.cumsum(rng.geometric(0.135, len(df)))      # the sequence is shared with other ledgers
    kmap = pd.Series(txn, index=df["key"].values)
    ref = np.where(df["ref"].values >= 0, kmap.reindex(df["ref"].values).values, -1)
    P.ledger = df.assign(txn=txn, refn=ref)
    out = pd.DataFrame({
        "txn_id": txn,
        "account_no": df["acct"].values,
        "value_date": iso(df["vdate"].values),
        "posting_date": iso(df["pdate"].values),
        "txn_code": df["code"].values,
        "amount_aud": np.char.mod("%.2f", df["amount"].values),
        "related_txn_id": np.where(ref >= 0, ref.astype(np.int64).astype(str), ""),
    })
    out.to_csv(path, index=False)
    return out


# ------------------------------------------------------------------------------------------- the valuation register
VALUERS = ["Hartley Valuation Partners", "Goulburn Valley Valuers", "Southern Plains Property Valuers",
           "Bellarine Valuation Group", "Riverina Valuation Services", "Mallee and Wimmera Valuers",
           "Port Phillip Property Advisory", "Kiewa Valley Valuations", "Loddon Campaspe Valuers",
           "Westernport Valuation Co"]
AVM = "Automated valuation model"


def write_valuations(P, path):
    V = P.val
    rng = rs(7)
    rng2 = rs(16)
    n = len(V)
    first = V["first"].values
    life = V["life"].values
    pcl = P.L["pcl"][life]
    u = rng2.random(n)
    vt = np.where(first, np.where(u < 0.86, "Full", "Kerbside"),
                  np.where(u < 0.48, "Desktop", np.where(u < 0.73, "Kerbside", np.where(u < 0.90, "Full", "AVM"))))
    # panel firms by region: the regional firms take regional securities
    metro_firms = np.array([0, 3, 6, 9])
    reg_firms = np.array([1, 2, 4, 5, 7, 8])
    fi = np.where(pcl == 2, reg_firms[rng2.integers(0, len(reg_firms), n)],
                  metro_firms[rng2.integers(0, len(metro_firms), n)])
    firm = np.where(vt == "AVM", AVM, np.array(VALUERS)[fi])
    df = pd.DataFrame({"life": life, "date": V["date"].values, "value": V["value"].values, "vtype": vt, "firm": firm})
    # a panel resubmission repeats some valuations on the same day under a new reference
    dup = np.where(rng.random(n) < 0.012)[0]
    df = pd.concat([df, df.iloc[dup]], ignore_index=True)
    df = df.sort_values(["date", "life"], kind="stable").reset_index(drop=True)
    ref = 300000 + np.cumsum(rng2.geometric(0.29, len(df)))        # shared with the bank's other lending
    out = pd.DataFrame({
        "valuation_ref": ["V%07d" % r for r in ref],
        "security_id": P.sec[df["life"].values],
        "loan_id": P.ids[df["life"].values],
        "valuation_date": dmon(df["date"].values),
        "valuation_amt": np.char.mod("%.0f", df["value"].values),
        "valuation_type": df["vtype"].values,
        "valuer": df["firm"].values,
    })
    out.to_csv(path, index=False)
    return out


# ------------------------------------------------------------------------------------- the recoveries database
OFFICERS = ["J. Kowalczyk", "R. Tan", "S. Okafor", "L. Brennan", "M. Vasquez", "D. Hollis", "A. Petrakis",
            "K. Lindqvist"]


def _bd(t, day):
    """a business day of month t, day counted from 0, as a datetime64[D] scalar"""
    return bday(np.array([mstart(t) + int(day)]))[0]


def _me(t):
    return mend(np.array([t]))[0]


def recovery_postings(P):
    """each default's case and its postings: the balance transferred in, default interest each month to the sale,
    the costs as the invoices arrive, the sale proceeds, and the shortfall written off or the surplus remitted; a
    case that cures is reinstated under an arrangement and stays with Collections"""
    W = P.W
    rng = rs(8)
    C = W.cases
    n = len(C)
    life = C[:, 0].astype(int)
    tdef = C[:, 1].astype(int)
    bal = money(C[:, 2])
    cured = C[:, 3] == 1
    tres = C[:, 4].astype(int)
    price = np.round(C[:, 5] / 500.0) * 500.0
    cost = money(C[:, 6])
    ddate = mend(tdef)
    order = np.lexsort((rng.random(n), tdef))
    seq = np.zeros(n, int)
    cnt = {}
    for i in order:
        cnt[tdef[i]] = cnt.get(tdef[i], 0) + 1
        seq[i] = cnt[tdef[i]]
    ym = np.datetime_as_string(ddate, unit="M")
    case_id = np.array(["RC%s%s-%03d" % (y[2:4], y[5:7], s) for y, s in zip(ym, seq)])
    rows = []
    status = np.empty(n, object)
    outcome = np.empty(n, object)
    closed = np.empty(n, object)
    for i in range(n):
        cid = case_id[i]
        rows.append((cid, ddate[i], "OPN", bal[i]))
        if cured[i]:
            if tres[i] <= T:
                d = _bd(tres[i], rng.integers(0, 26))
                rows.append((cid, d, "RIN", -bal[i]))
                status[i], outcome[i], closed[i] = "Closed", "Reinstated", d
            else:
                status[i], outcome[i], closed[i] = "Open", "", None
            continue
        ts = tres[i] - tdef[i]
        interest = float(money(bal[i] * core.DEFAULT_RATE / 1200.0))
        for m in range(1, ts + 1):
            if tdef[i] + m <= T:
                rows.append((cid, _me(tdef[i] + m), "DIN", interest))
        # the costs of the sale, split across the invoices that make them up
        parts = np.array([6200.0, 750.0, 0.026 * price[i], 0.009 * price[i], 900.0]) * np.exp(rng.normal(0, 0.15, 5))
        parts = parts / parts.sum() * cost[i]
        cents = np.round(parts, 2)
        cents[-1] = round(cost[i] - cents[:-1].sum(), 2)
        lgl_t = sorted(set(min(tdef[i] + 1 + int(x), tres[i]) for x in rng.integers(0, max(ts - 1, 1), 2)))
        lgl = [round(cents[0] * 0.6, 2)] if len(lgl_t) == 2 else []
        lgl.append(round(cents[0] - sum(lgl), 2))
        sale_day = _bd(tres[i], rng.integers(2, 17))
        late_day = _bd(tres[i], rng.integers(18, 26))
        late_day = max(late_day, np.busday_offset(sale_day, 1, roll="forward"))   # the invoice follows the proceeds
        posts = [(_bd(min(tdef[i] + 1, tres[i]), rng.integers(0, 20)), "VAL", cents[1])]
        for tl, a in zip(lgl_t, lgl):
            posts.append((_bd(tl, rng.integers(0, 26)), "LGL", a))
        t_mkt = max(tres[i] - int(rng.integers(1, 3)), tdef[i] + 1)
        posts.append((_bd(t_mkt, rng.integers(0, 26)), "MKT", cents[3]))
        posts.append((sale_day, "AGT", cents[2]))
        posts.append((late_day, "LCI", cents[4]))
        for d, c, a in posts:
            if month_of(np.array([d]))[0] <= T:
                rows.append((cid, d, c, float(a)))
        if tres[i] <= T:
            rows.append((cid, sale_day, "SLP", -float(price[i])))
            acc = round(interest * ts, 2)
            resid = round(float(bal[i]) + acc + round(float(cents.sum()), 2) - float(price[i]), 2)
            if resid > 0:
                rows.append((cid, _me(tres[i]), "WOF", -resid))
            elif resid < 0:
                rows.append((cid, _me(tres[i]), "SUR", -resid))
            status[i], outcome[i], closed[i] = "Closed", "Mortgagee sale", _me(tres[i])
        else:
            status[i], outcome[i], closed[i] = "Open", "", None
    post = pd.DataFrame(rows, columns=["case_id", "date", "code", "amount"])
    post["date"] = np.array([np.datetime64(x, "D") for x in post["date"].values])
    rank = {"OPN": 0, "VAL": 1, "LGL": 2, "MKT": 3, "SLP": 4, "AGT": 5, "LCI": 6, "DIN": 7, "RIN": 8, "WOF": 9,
            "SUR": 9}
    post["rank"] = post["code"].map(rank)
    post = post.sort_values(["date", "case_id", "rank"], kind="stable").reset_index(drop=True)
    post["posting_id"] = 880000 + np.cumsum(rng.geometric(0.34, len(post)))
    # the collections system was re-keyed at the July 2022 migration: every case carries the loan's current number
    cases = pd.DataFrame({"case_id": case_id, "loan_ref": P.ids[life], "security_id": P.sec[life],
                          "default_date": iso(ddate), "balance_at_default": bal,
                          "case_officer": np.array(OFFICERS)[rng.integers(0, len(OFFICERS), n)],
                          "case_status": status, "resolution": outcome,
                          "closed_date": [None if c is None else str(np.datetime64(c, "D")) for c in closed]})
    cases = cases.sort_values("case_id", kind="stable").reset_index(drop=True)
    return cases, post


POST_DESC = {"OPN": "Balance transferred from servicing at default", "DIN": "Default interest charged",
             "VAL": "Valuation and inspection fee", "LGL": "Legal costs", "MKT": "Marketing and auction costs",
             "AGT": "Selling agent commission", "LCI": "Final costs invoice", "SLP": "Mortgagee sale proceeds",
             "WOF": "Shortfall written off", "SUR": "Surplus remitted to mortgagor",
             "RIN": "Arrears cleared, account reinstated under arrangement"}


def write_recoveries(P, path):
    cases, post = recovery_postings(P)
    P.cases_df, P.post_df = cases, post
    if os.path.exists(path):
        os.remove(path)
    con = sqlite3.connect(path)
    cur = con.cursor()
    cur.execute("PRAGMA page_size = 4096")
    cur.execute("CREATE TABLE recovery_case (case_id TEXT PRIMARY KEY, loan_ref TEXT NOT NULL, security_id TEXT, "
                "default_date TEXT NOT NULL, balance_at_default NUMERIC NOT NULL, case_officer TEXT, "
                "case_status TEXT NOT NULL, resolution TEXT, closed_date TEXT)")
    cur.execute("CREATE TABLE posting_type (posting_type TEXT PRIMARY KEY, description TEXT NOT NULL)")
    cur.execute("CREATE TABLE case_posting (posting_id INTEGER PRIMARY KEY, case_id TEXT NOT NULL REFERENCES "
                "recovery_case(case_id), posting_date TEXT NOT NULL, posting_type TEXT NOT NULL REFERENCES "
                "posting_type(posting_type), amount NUMERIC NOT NULL)")
    cur.executemany("INSERT INTO posting_type VALUES (?, ?)", sorted(POST_DESC.items()))
    cur.executemany("INSERT INTO recovery_case VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
                    [(r.case_id, r.loan_ref, r.security_id, r.default_date, float("%.2f" % r.balance_at_default),
                      r.case_officer, r.case_status, r.resolution or None, r.closed_date)
                     for r in cases.itertuples(index=False)])
    cur.executemany("INSERT INTO case_posting VALUES (?, ?, ?, ?, ?)",
                    [(int(r.posting_id), r.case_id, str(np.datetime64(r.date, "D")), r.code, float("%.2f" % r.amount))
                     for r in post.itertuples(index=False)])
    cur.execute("CREATE INDEX ix_posting_case ON case_posting (case_id)")
    con.commit()
    cur.execute("VACUUM")
    con.close()
    return cases, post


# ---------------------------------------------------------------------------------- rates, index, codes, broker
def write_rates(P, path):
    rows = [("2019-01-01", "%g" % core.RATE[0])]
    for t in RATE_MONTHS:
        rows.append((str(P.rate_day[t]), "%g" % core.RATE[t - T0]))
    pd.DataFrame(rows, columns=["effective_date", "variable_rate_pct"]).to_csv(path, index=False)


INDEX_BASE_T = -24                           # December 2019 = 100


def index_levels():
    n = core.IX0 + (T - T0) + 1
    base = core.IX0 + (INDEX_BASE_T - T0)
    return np.round(100.0 * np.exp(core.LIX[:, :n] - core.LIX[:, base:base + 1]), 2)


def write_index(P, path):
    lv = index_levels()
    months = np.datetime_as_string(np.datetime64("2006-01", "M") + np.arange(lv.shape[1]), unit="M")
    pd.DataFrame({"month": months, "metro_dwelling_index": np.char.mod("%.2f", lv[0]),
                  "regional_dwelling_index": np.char.mod("%.2f", lv[1])}).to_csv(path, index=False)


def write_codes(P, path):
    rows = []
    for c, nme in zip(BOOK_CODE, BOOK_NAME):
        rows.append(("BOOK", c, nme))
    for c, nme in zip(PROD_CODE, PROD_NAME):
        rows.append(("PRODUCT", c, nme))
    rows += [("STATUS", "CURR", "Performing, no instalment unmet"),
             ("STATUS", "ARRS", "Performing, in arrears"),
             ("STATUS", "DFLT", "Default, transferred to Collections and Recoveries"),
             ("STATUS", "PDOF", "Paid out, account discharged"),
             ("STATUS", "A", "Active (legacy platform, to June 2022)"),
             ("STATUS", "B", "Active in arrears (legacy platform, to June 2022)"),
             ("STATUS", "R", "Recoveries (legacy platform, to June 2022)"),
             ("STATUS", "X", "Closed (legacy platform, to June 2022)"),
             ("TXN", "DDD", "Direct debit dishonoured"),
             ("TXN", "RPD", "Re-presented debit dishonoured"),
             ("TXN", "RPC", "Re-presented debit cleared"),
             ("TXN", "MIS", "Scheduled instalment not received"),
             ("TXN", "ARP", "Arrangement payment"),
             ("TXN", "RDW", "Redraw of payments in advance"),
             ("TXN", "PYO", "Discharge payout"),
             ("TXN", "REV", "Reversal")]
    for k, v in sorted(POST_DESC.items()):
        rows.append(("RECOVERY_POSTING", k, v))
    for c in CLASS_NAME:
        rows.append(("SECURITY_CLASS", c, c))
    for v in ("Full", "Kerbside", "Desktop", "AVM"):
        rows.append(("VALUATION_TYPE", v, {"Full": "Full inspection", "Kerbside": "External inspection",
                                           "Desktop": "Desktop assessment", "AVM": "Automated valuation model"}[v]))
    pd.DataFrame(rows, columns=["code_set", "code", "description"]).to_csv(path, index=False)


AGGREGATORS = ["Coastal Mortgage Network", "Inland Broker Group", "Tableland Lending Group", "Harbour Finance Network"]


def write_broker(P, path):
    """trail and upfront commission paid in 2026 on loans introduced by brokers"""
    W, L = P.W, P.L
    rng = rs(10)
    act = np.unique(W.LIFE[49:][W.LIFE[49:] >= 0])
    act = np.union1d(act, np.where(L["o"] >= 48)[0])
    est = L["book"][act] == 5
    act = act[~est]
    brk = act[rng.random(len(act)) < np.array([0.52, 0.61, 0.38, 0.66, 0.31, 0.0])[L["book"][act]]]
    firms = np.array(["%s %s" % (a, b) for a in ("Ovens", "Murray", "Campaspe", "Goulburn", "Tarwin", "Yarra",
                                                    "Moorabool", "Barwon", "Avon", "Loddon")
                      for b in ("Mortgage Co", "Home Loans", "Finance Brokers")])
    firm = firms[rng.integers(0, len(firms), len(brk))]
    agg = np.array(AGGREGATORS)[rng.integers(0, len(AGGREGATORS), len(brk))]
    t_end = np.minimum(np.where(P.exit_t[brk] < 999, P.exit_t[brk], T), T)
    months = np.clip(t_end - np.maximum(L["o"][brk], 48), 0, 12)
    bal = core.bal_of(L["L0"][brk], L["typ"][brk], L["o"][brk], L["ioend"][brk], np.maximum(t_end, 49))
    trail = money(bal * 0.0015 / 12.0 * months * np.exp(rng.normal(0, 0.02, len(brk))))
    upfront = money(np.where(L["o"][brk] >= 49, L["L0"][brk] * 0.0065, 0.0))
    df = pd.DataFrame({"loan_id": P.ids[brk], "aggregator": agg, "broker_firm": firm,
                       "upfront_paid_2026": np.char.mod("%.2f", upfront), "trail_paid_2026": np.char.mod("%.2f", trail)})
    df = df[(upfront > 0) | (trail > 0)].sort_values("loan_id", kind="stable")
    df.to_csv(path, index=False)


def write_all(out, P=None):
    P = Pack() if P is None else P
    os.makedirs(out, exist_ok=True)
    write_tape(P, os.path.join(out, FILES["tape"]))
    write_register(P, os.path.join(out, FILES["register"]))
    write_ledger(P, os.path.join(out, FILES["ledger"]))
    write_valuations(P, os.path.join(out, FILES["valuations"]))
    write_recoveries(P, os.path.join(out, FILES["recoveries"]))
    write_rates(P, os.path.join(out, FILES["rates"]))
    write_index(P, os.path.join(out, FILES["index"]))
    write_codes(P, os.path.join(out, FILES["codes"]))
    write_broker(P, os.path.join(out, FILES["broker"]))
    return P


if __name__ == "__main__":
    import time
    t0 = time.time()
    out = sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else os.path.join(os.path.dirname(HERE), "target")
    write_all(out)
    for name in sorted(os.listdir(out)):
        print("%11d  %s" % (os.path.getsize(os.path.join(out, name)), name))
    print("%.1f s" % (time.time() - t0))
