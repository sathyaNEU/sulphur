"""The golden's reading of the cut pack: the files under target/ into core.py's arrays, on the definitions the
allowance policy files (default from the first month end at 90 days past due or the write-off month, whichever is
first; performing at a balance date when on the books and not in default; a loan moved to a new number the same
loan; balances the ledger's scheduled balances). Nothing here knows the world.

    import reader; R = reader.read(target)
"""
import datetime as dt
import os
import sys

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import core as C  # noqa: E402
import world as WD  # noqa: E402

F = WD.FILES
TGT = os.path.join(os.path.dirname(HERE), "target")
CODE_BOOK = {v: k for k, v in WD.BOOK_CODE.items()}
LEGACY = {"C": "CUR", "A": "ARR", "D": "DEF", "W": "WOF", "P": "PDO", "M": "MAT", "T": "TRF"}
GR = {"A": 0, "B": 1, "C": 2}


def month_index(s):
    """A date as written (dd/mm/yyyy before the April 2021 migration, ISO after) to months after January 2019."""
    if "/" in s:
        d, m, y = s.split("/")
    else:
        y, m, d = s.split("-")
    return (int(y) - 2019) * 12 + int(m) - 1


def quarter_index(s):
    y, q = s.split("-Q")
    return (int(y) - 2019) * 4 + int(q) - 1


def register(tgt=TGT):
    reg = pd.read_csv(os.path.join(tgt, F["register"]), dtype=str, keep_default_na=False)
    orig = reg[reg["former_loan_no"] == ""]
    moved = reg[reg["former_loan_no"] != ""]
    ident = {int(a): int(b) for a, b in zip(moved["loan_no"], moved["former_loan_no"])}
    out = {}
    for code, g in orig.groupby("book", sort=False):
        b = CODE_BOOK[code]
        g = g.sort_values("loan_no", key=lambda s: s.astype(np.int64))
        out[b] = {"loan_no": g["loan_no"].astype(np.int64).to_numpy(),
                  "o": np.array([month_index(s) for s in g["written"]], int),
                  "grade": g["risk_grade"].map(GR).to_numpy().astype(int),
                  "amount": g["amount_nzd"].astype(float).to_numpy(),
                  "p_app": g["approval_rate_pct"].astype(float).to_numpy() / 100.0,
                  "cust": g["customer_no"].to_numpy(), "anzsic": g["anzsic"].to_numpy(),
                  "branch": g["branch"].to_numpy(), "product": g["product"].to_numpy()}
    return out, ident, reg


def ledger(tgt, books, ident):
    """Each loan's months on the ledger, the first row of a month standing (a reversal re-run's second row set
    aside), under its first loan number."""
    L = pd.read_csv(os.path.join(tgt, F["ledger"]), dtype={"loan_no": np.int64, "month_end": str, "product": str,
                                                           "sched_balance_nzd": float, "days_past_due": np.int32,
                                                           "status": str})
    months = {s: month_index(s) for s in L["month_end"].unique()}
    t = L["month_end"].map(months).to_numpy()
    st = L["status"].map(lambda s: LEGACY.get(s, s)).to_numpy()
    no = L["loan_no"].to_numpy()
    no = np.array([ident.get(int(k), int(k)) for k in no], np.int64) if ident else no
    # global ids: book by book in register order
    gid_of = {}
    base = 0
    for b in C.BOOKS:
        for j, k in enumerate(books[b]["loan_no"]):
            gid_of[int(k)] = base + j
        books[b]["base"] = base
        base += len(books[b]["loan_no"])
    gid = np.fromiter((gid_of[int(k)] for k in no), np.int64, len(no))
    key = gid * 200 + t
    _, first = np.unique(key, return_index=True)
    first.sort()
    return {"gid": gid[first], "t": t[first], "status": st[first], "dpd": L["days_past_due"].to_numpy()[first],
            "bal": L["sched_balance_nzd"].to_numpy()[first], "n_rows": len(L), "n_dup": len(L) - len(first)}


def flows(tgt):
    """Each business customer's net foreign-currency share over the last four and the last eight quarters of its
    summary: foreign-currency receipts over all receipts less foreign-currency payments over all payments."""
    S = pd.read_csv(os.path.join(tgt, F["flows"]), dtype={"customer_no": str, "quarter": str, "currency": str,
                                                          "receipts_nzd": float, "payments_nzd": float})
    q = S["quarter"].map(quarter_index)
    last = q.groupby(S["customer_no"]).transform("max")
    fx = S["currency"] != "NZD"
    out = {"rows": len(S), "customers": int(S["customer_no"].nunique()), "first": S["quarter"].min(),
           "last": S["quarter"].max()}
    for k, win in (("e12", 4), ("e24", 8)):
        m = q > last - win
        g = S[m].assign(fr=S["receipts_nzd"].where(fx, 0.0), fp=S["payments_nzd"].where(fx, 0.0)).groupby(
            "customer_no")[["receipts_nzd", "payments_nzd", "fr", "fp"]].sum()
        share = g["fr"] / g["receipts_nzd"] - g["fp"] / g["payments_nzd"]
        out[k] = share.to_dict()
    return out


def twi(tgt):
    T = pd.read_csv(os.path.join(tgt, F["twi"]), dtype={"month": str, "twi_index": float})
    return T["month"].to_numpy(), T["twi_index"].to_numpy()


def flood_months(tgt):
    """The first month of the declarations over each district book's branch areas."""
    D = pd.read_csv(os.path.join(tgt, F["decl"]), dtype=str)
    B = pd.read_csv(os.path.join(tgt, F["branch"]), dtype=str)
    out = {}
    for b, reg in (("east", "Eastern"), ("north", "Northern")):
        tas = set(B.loc[B["region"] == reg, "territorial_authority"])
        d = D[D["area"].isin(tas)].copy()
        d["t"] = [month_index(s) for s in d["declared"]]
        d["n"] = d.groupby("t")["area"].transform("nunique")
        # the declaration that covers most of the district's areas at once
        out[b] = int(d.sort_values(["n", "t"], ascending=[False, True])["t"].iloc[0])
    return out


def read(tgt=TGT):
    books, ident, reg = register(tgt)
    Lg = ledger(tgt, books, ident)
    sh = flows(tgt)
    months, idx = twi(tgt)
    ntot = sum(len(books[b]["loan_no"]) for b in C.BOOKS)
    gid, t, st, dpd, bal = Lg["gid"], Lg["t"], Lg["status"], Lg["dpd"], Lg["bal"]
    is_def = (st == "DEF") | (st == "WOF") | (dpd >= 90)
    big = 10 ** 6
    tdef = np.full(ntot, big)
    np.minimum.at(tdef, gid[is_def], t[is_def])
    tpay = np.full(ntot, big)
    m = st == "PDO"
    np.minimum.at(tpay, gid[m], t[m])
    tmat = np.full(ntot, big)
    m = st == "MAT"
    np.minimum.at(tmat, gid[m], t[m])
    tfirst = np.full(ntot, big)
    np.minimum.at(tfirst, gid, t)
    tlast = np.full(ntot, -1)
    np.maximum.at(tlast, gid, t)
    b95 = np.zeros(ntot)
    m = t == C.T_OBS - 1
    b95[gid[m]] = bal[m]
    b83 = np.zeros(ntot)
    m = t == C.T_OBS - 13
    b83[gid[m]] = bal[m]
    W = {}
    for b in C.BOOKS:
        r = books[b]
        n = len(r["loan_no"])
        g = slice(r["base"], r["base"] + n)
        o = r["o"]
        td, tp, tm, t0, t1 = tdef[g], tpay[g], tmat[g], tfirst[g], tlast[g]
        # the month a loan leaves: its default month, its payout month, or one past its last month at maturity
        exit_t = np.minimum(np.minimum(td, tp), np.where(tm < big, tm + 1, big))
        open_ = exit_t >= big
        assert np.all(t1[open_] == C.T_OBS - 1), "a loan leaves the ledger with no exit row: %s" % b
        assert np.all(t0 == np.maximum(o, 0)), "a loan's first ledger month is not its first month on the books"
        exit_t = np.where(open_, o + C.TERM, exit_t)
        defaulted = (td < big) & (td <= tp) & (td <= tm)
        tt = np.arange(C.T_OBS)[None, :]
        end = np.minimum(np.minimum(exit_t, o + C.TERM - 1), C.T_OBS - 1)
        at_risk = (tt >= t0[:, None]) & (tt <= end[:, None])
        dflt = np.zeros((n, C.T_OBS), bool)
        k = np.nonzero(defaulted)[0]
        dflt[k, td[k]] = True
        gone = np.minimum(np.minimum(td, tp), tm)          # the month of the default, payout or last instalment
        perf = (t1 == C.T_OBS - 1) & (gone > C.T_OBS - 1)
        perf83 = (t0 <= C.T_OBS - 13) & (gone > C.T_OBS - 13)
        e12 = np.zeros(n)
        e24 = np.zeros(n)
        if b in ("trade", "agri"):
            e12 = np.array([sh["e12"][c] for c in r["cust"]])
            e24 = np.array([sh["e24"][c] for c in r["cust"]])
        W[b] = dict(o=o, n=n, grade=r["grade"], amount=r["amount"], p_app=r["p_app"], exit_t=exit_t,
                    defaulted=defaulted, at_risk=at_risk, dflt=dflt, perf=perf, bal=np.where(perf, b95[g], 0.0),
                    perf83=perf83, bal83=np.where(perf83, b83[g], 0.0), e_obs12=e12, e_obs24=e24,
                    loan_no=r["loan_no"], anzsic=r["anzsic"], cust=r["cust"])
    return {"W": W, "twi_months": months, "twi": idx, "events": flood_months(tgt), "n_rows": Lg["n_rows"],
            "n_dup": Lg["n_dup"], "n_moved": len(ident), "register": reg, "n_flow_rows": sh["rows"],
            "n_customers": sh["customers"], "flow_quarters": (sh["first"], sh["last"])}
