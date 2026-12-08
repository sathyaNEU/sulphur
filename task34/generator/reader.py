"""Murray Plains Bank's files read back into the loan-month arrays the estimators run on. Reads only the cut pack:
the servicing tape with its repeated rows resolved (the later processing stamp) and the Eastlake loans' former
identifiers mapped through the register; the payment exceptions netted (a dishonour reversed, or re-presented and
cleared, is no missed instalment; a redraw posted in error and reversed is no redraw); the valuation register's
same-day repeats taken once; each default's case summed from the recoveries database; the lending rate and the two
price indices from their own series. Nothing here touches the world the pack was cut from.

One column per loan on the register, one row per month end from December 2021 (t = 0) to December 2026 (t = 60).
A loan settled in a month has its first row that month and its first instalment the month after, so the month it
settled is a state (it is performing at that month end) and never a transition (nothing fell due in it)."""
import importlib.util
import os
import sqlite3
import sys

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
FILES = {
    "tape": "servicing_tape_2022_2026.csv",
    "register": "loan_register.csv",
    "ledger": "payment_exceptions_ledger.csv",
    "valuations": "valuation_register.csv",
    "recoveries": "collections_recoveries.db",
    "rates": "variable_rate_history.csv",
    "index": "dwelling_price_index.csv",
    "codes": "reference_codes.csv",
    "carried": "allowance_carried_2026-12-31.xlsx",
}
BOOK_CODE = ["OOV", "FHB", "CNL", "INV", "RLS", "EBL"]      # core's book order
PROD_CODE = ["SVP", "BVP", "IOP"]                           # repayment type 0, 1, 2
CLASS_NAME = ["Metropolitan house", "Metropolitan unit", "Regional dwelling"]
EVENT = {"CURR": 0, "ARRS": 0, "A": 0, "B": 0, "DFLT": 1, "R": 1, "PDOF": 2, "X": 2}
T0, T, H = -35, 60, 12
INDEX_FROM = (2006, 1)                                      # the price index's first month
IX0 = 156                                                   # January 2019 (t = T0) counted from January 2006
CAP, CATCH = 24.0, 0.5                                      # the product terms: the cap and the arrangement
OVER_CENTS = 0.02                                           # an instruction this far off an instalment is a choice
# checks.py's mess-neutrality test (dataset-generation section 7.1, R2) reads the pack with one Layer 1 item mishandled:
# "repeats_earlier" keeps the earlier of a loan-month's two tape rows; "former_dropped" drops every row keyed by an
# Eastlake building-society number; "reversals_kept" leaves reversed postings live; "represented_missed" counts a
# dishonour re-presented and cleared as a missed instalment; "valuation_repeats_kept" keeps same-day repeat
# valuations; "late_costs_dropped" leaves out the final costs invoice posted after a sale. Empty in every build.
MISHANDLE = frozenset()


class NS(object):
    pass


def month_t(year, month):
    return (np.asarray(year) - 2021) * 12 + np.asarray(month) - 12


def t_of_iso(s):
    s = pd.Series(s, dtype=str)
    return month_t(s.str[0:4].astype(int).values, s.str[5:7].astype(int).values)


def t_of_any(s):
    """month index of a date written as yyyy-mm-dd or dd/mm/yyyy"""
    s = pd.Series(s, dtype=str)
    out = np.zeros(len(s), int)
    u = pd.Series(s.unique())
    iso = u.str.match(r"^\d{4}-\d{2}-\d{2}$")
    dmy = u.str.match(r"^\d{2}/\d{2}/\d{4}$")
    assert (iso | dmy).all(), "a date in neither form: %s" % list(u[~(iso | dmy)][:3])
    tt = np.where(iso, month_t(u.str[0:4].where(iso, "2021").astype(int), u.str[5:7].where(iso, "12").astype(int)),
                  month_t(u.str[6:10].where(dmy, "2021").astype(int), u.str[3:5].where(dmy, "12").astype(int)))
    m = pd.Series(tt, index=u.values)
    out[:] = m.reindex(s.values).values
    return out


MON = {m: i + 1 for i, m in enumerate(["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov",
                                       "Dec"])}


def estimators():
    """core.py's estimators in a module of their own, reading the pack's price index and lending rates in place of the
    world's, and a loan's state at a month end from the tape: its scheduled balance, and its repayment instruction as
    it stands at that month end (the policy holds instructions at their settings on the date of the state)"""
    spec = importlib.util.spec_from_file_location("core_on_pack", os.path.join(HERE, "core.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def patch(mod, P):
    """point the estimators at the pack: the price index, the lending rate's step-up at each month, and the state"""
    mod.LIX = P.LIX
    mod.DOSE = P.DOSE

    def state_at(W, t=T):
        lf = W.LIFE[t]
        m = (lf >= 0) & (W.EV[t] == 0)
        a = mod.attrs(W, lf[m])
        a["slot"] = np.where(m)[0]
        a["life"] = lf[m]
        a["stopped"], a["d"], a["b"] = W.STP[t][m], W.D[t][m], W.B[t][m].astype(float)
        a["bal"] = W.BAL[t][m].astype(float)
        a["vol"] = W.GAIN[t][m].astype(float)
        a["keep"] = np.zeros(int(m.sum()), bool)
        a["t"] = t
        return a
    mod.state_at = state_at
    return mod


# ----------------------------------------------------------------------------------------------------- the readers
def read_codes(target):
    c = pd.read_csv(os.path.join(target, FILES["codes"]), dtype=str, keep_default_na=False)
    return c


def norm_code(s):
    return pd.Series(s, dtype=str).str.strip().str.upper().values


def read_register(target):
    r = pd.read_csv(os.path.join(target, FILES["register"]), dtype=str, keep_default_na=False)
    r = r.sort_values("loan_id", kind="stable").reset_index(drop=True)
    n = len(r)
    assert r["loan_id"].is_unique
    R = NS()
    R.df = r
    R.n = n
    R.ids = r["loan_id"].values
    R.index = pd.Series(np.arange(n), index=r["loan_id"].values)
    former = r["former_loan_id"].values
    has = former != ""
    R.former = pd.Series(np.arange(n)[has], index=former[has])
    bc = {c: i for i, c in enumerate(BOOK_CODE)}
    pc = {c: i for i, c in enumerate(PROD_CODE)}
    R.book = np.array([bc[x] for x in norm_code(r["book_cd"])], np.int8)
    R.typ = np.array([pc[x] for x in norm_code(r["product_cd"])], np.int8)
    R.grade = r["credit_grade"].astype(int).values.astype(np.int8)
    R.pcl = np.array([CLASS_NAME.index(x.strip()) for x in r["security_class"]], np.int8)
    R.L0 = r["original_amount"].astype(float).values
    R.o = t_of_iso(r["settlement_date"].values).astype(np.int32)
    io = R.typ == 2
    R.ioend = np.full(n, -9999, np.int32)
    R.ioend[io] = t_of_iso(r["io_expiry_date"].values[io])
    R.sec = r["security_id"].values
    return R


def key_of(R, ids):
    """the register's column for each identifier a system shows, the Eastlake building-society numbers included"""
    ids = pd.Series(ids, dtype=str).str.strip()
    j = R.index.reindex(ids.values).values.astype(float).copy()
    miss = np.isnan(j)
    if miss.any():
        if "former_dropped" in MISHANDLE:
            return np.where(miss, -1, np.nan_to_num(j, nan=-1)).astype(np.int64)
        j[miss] = R.former.reindex(ids.values[miss]).values
    assert not np.isnan(j).any(), "identifiers on no register row: %s" % list(ids.values[np.isnan(j)][:5])
    return j.astype(np.int64)


def read_rates(target):
    """the lending rate in force at each month end from January 2019 to December 2027, held at its last setting"""
    r = pd.read_csv(os.path.join(target, FILES["rates"]), dtype=str)
    d = pd.to_datetime(r["effective_date"]).values.astype("datetime64[D]")
    v = r["variable_rate_pct"].astype(float).values
    order = np.argsort(d, kind="stable")
    d, v = d[order], v[order]
    out = np.zeros(T + H - T0 + 1)
    for i, t in enumerate(range(T0, T + H + 1)):
        me = (np.datetime64("2021-12", "M") + np.timedelta64(t + 1, "M")).astype("datetime64[D]") - np.timedelta64(1, "D")
        k = np.searchsorted(d, me, side="right") - 1
        out[i] = v[max(k, 0)]
    return out


def read_index(target):
    x = pd.read_csv(os.path.join(target, FILES["index"]), dtype=str)
    first = x["month"].iloc[0]
    assert first == "%04d-%02d" % INDEX_FROM, first
    return np.log(np.array([x["metro_dwelling_index"].astype(float).values,
                            x["regional_dwelling_index"].astype(float).values]))


def pmt(r, n=300):
    i = r / 1200.0
    return i / (1 - (1 + i) ** (-n))


def read_tape(target, R):
    tp = pd.read_csv(os.path.join(target, FILES["tape"]), dtype={
        "loan_id": str, "month_end": str, "book_cd": str, "product_cd": str, "dpd_band": str, "status_cd": str,
        "processed_at": str})
    info = {"tape_rows": len(tp)}
    tp["t"] = t_of_any(tp["month_end"].values)
    tp["j"] = key_of(R, tp["loan_id"].values)
    info["rekeyed_rows"] = int((~tp["loan_id"].isin(R.index.index)).sum())
    tp = tp[tp["j"] >= 0]
    tp = tp.sort_values(["j", "t", "processed_at"], kind="stable")
    dup = tp.duplicated(["j", "t"], keep="first" if "repeats_earlier" in MISHANDLE else "last")
    info["repeated_rows"] = int(dup.sum())
    tp = tp[~dup].reset_index(drop=True)
    info["loan_months"] = len(tp)
    info["loans_on_tape"] = int(tp["j"].nunique())
    st = norm_code(tp["status_cd"].values)
    tp["ev"] = np.array([EVENT[x] for x in st], np.int8)
    return tp, info


def io_instruction(tp, R):
    """the debit an interest-only loan pays: its repayment instruction against its instalment due in every month the
    tape shows it, through the rate's rises and cuts and the month its interest-only period ends"""
    x = tp.loc[R.typ[tp["j"].values] == 2, ["j", "t", "instalment_due", "repayment_instruction"]].sort_values(["j", "t"])
    jj, tt = x["j"].values, x["t"].values
    inst, instr = x["instalment_due"].values, x["repayment_instruction"].values
    at_due = np.abs(instr - inst) <= 0.005
    nxt = (jj[1:] == jj[:-1]) & (tt[1:] == tt[:-1] + 1)
    step = inst[1:] - inst[:-1]
    rise, cut = nxt & (step > 0.5), nxt & (step < -0.5)
    conv = rise & (tt[1:] == R.ioend[jj[1:]])
    return {"io_loan_months": int(len(x)), "io_at_due": int(at_due.sum()),
            "io_below_due": int((instr < inst - 0.005).sum()), "io_rises": int(rise.sum()),
            "io_rises_at_due": int((rise & at_due[1:]).sum()), "io_conversions": int(conv.sum()),
            "io_conversions_at_due": int((conv & at_due[1:]).sum()), "io_cuts": int(cut.sum()),
            "io_cuts_at_due": int((cut & at_due[1:]).sum())}


def read_ledger(target, R):
    lg = pd.read_csv(os.path.join(target, FILES["ledger"]), dtype={"account_no": str, "related_txn_id": str,
                                                                    "txn_code": str}, keep_default_na=False)
    info = {"ledger_rows": len(lg)}
    lg["j"] = key_of(R, lg["account_no"].values)
    lg = lg[lg["j"] >= 0].reset_index(drop=True)
    lg["t"] = t_of_iso(lg["value_date"].values)
    code = norm_code(lg["txn_code"].values)
    rel = lg["related_txn_id"].values
    reversed_ = set(rel[(code == "REV") & (rel != "")].astype(np.int64))
    cleared = set(rel[(code == "RPC") & (rel != "")].astype(np.int64))
    if "reversals_kept" in MISHANDLE:
        reversed_ = set()
    if "represented_missed" in MISHANDLE:
        cleared = set()
    txn = lg["txn_id"].values.astype(np.int64)
    live = ~np.isin(txn, list(reversed_)) & (code != "REV")
    info["reversed"] = int(len(reversed_))
    ddd = (code == "DDD") & live
    info["dishonours_cleared"] = int((ddd & np.isin(txn, list(cleared))).sum())
    stop = (ddd & ~np.isin(txn, list(cleared))) | ((code == "MIS") & live)
    rdw = (code == "RDW") & live
    S = lg.loc[stop, ["j", "t"]].drop_duplicates()
    D = lg.loc[rdw, ["j", "t", "amount_aud"]].copy()
    D["amount"] = D["amount_aud"].astype(float)
    D = D.groupby(["j", "t"], as_index=False)["amount"].sum()
    info["stopped_months"] = len(S)
    info["redraws"] = len(D)
    return S, D, info


def read_valuations(target, R):
    v = pd.read_csv(os.path.join(target, FILES["valuations"]), dtype=str, keep_default_na=False)
    info = {"valuation_rows": len(v)}
    v["j"] = key_of(R, v["loan_id"].values)
    d = v["valuation_date"].str.split("-", expand=True)
    v["date"] = pd.to_datetime(d[2] + "-" + d[1].map(MON).astype(str).str.zfill(2) + "-" + d[0].str.zfill(2)).values
    v["t"] = month_t(v["date"].dt.year.values, v["date"].dt.month.values)
    v["value"] = v["valuation_amt"].astype(float)
    dup = v.duplicated(["security_id", "date"], keep="first")
    info["same_day_repeats"] = int(dup.sum())
    if "valuation_repeats_kept" in MISHANDLE:
        dup[:] = False
    v = v[~dup].sort_values(["j", "date", "valuation_ref"], kind="stable").reset_index(drop=True)
    info["valuation_events"] = len(v)
    last = v.groupby("j").tail(1)
    tval = np.full(R.n, -9999, np.int32)
    vrec = np.zeros(R.n)
    tval[last["j"].values] = last["t"].values
    vrec[last["j"].values] = last["value"].values
    prev = v.groupby("j").shift(1)
    rep = prev["t"].notna().values
    pairs = np.column_stack([v["j"].values[rep], prev["t"].values[rep], prev["value"].values[rep],
                             v["t"].values[rep], v["value"].values[rep]]).astype(float)
    info["repeat_valuations"] = len(pairs)
    return tval, vrec, pairs, info


def read_recoveries(target, R):
    con = sqlite3.connect("file:%s?mode=ro" % os.path.join(target, FILES["recoveries"]), uri=True)
    cs = pd.read_sql_query("SELECT * FROM recovery_case", con)
    ps = pd.read_sql_query("SELECT * FROM case_posting", con)
    con.close()
    cs["j"] = key_of(R, cs["loan_ref"].values)
    cs = cs[cs["j"] >= 0].reset_index(drop=True)
    cs["tdef"] = t_of_iso(cs["default_date"].values)
    ps["code"] = norm_code(ps["posting_type"].values)
    if "late_costs_dropped" in MISHANDLE:
        ps = ps[ps["code"] != "LCI"]
    ps["amount"] = ps["amount"].astype(float)
    tot = ps.pivot_table(index="case_id", columns="code", values="amount", aggfunc="sum", fill_value=0.0)
    for c in ("SLP", "VAL", "LGL", "MKT", "AGT", "LCI", "DIN", "WOF", "SUR", "RIN"):
        if c not in tot.columns:
            tot[c] = 0.0
    tot = tot.reindex(cs["case_id"].values).fillna(0.0)
    res = cs["resolution"].fillna("").values
    cured = res == "Reinstated"
    sold = res == "Mortgagee sale"
    tres = np.full(len(cs), T + 1)
    closed = cs["closed_date"].fillna("").values
    tres[cured | sold] = t_of_iso(closed[cured | sold])
    cost = (tot["VAL"] + tot["LGL"] + tot["MKT"] + tot["AGT"] + tot["LCI"]).values
    price = -tot["SLP"].values
    loss = -tot["WOF"].values
    cases = np.column_stack([cs["j"].values, cs["tdef"].values, cs["balance_at_default"].astype(float).values,
                             cured.astype(float), tres, np.where(sold, price, 0.0), np.where(sold, cost, 0.0),
                             np.where(sold, tot["DIN"].values, 0.0), np.where(sold, loss, 0.0)]).astype(float)
    info = {"cases": len(cs), "sales_settled": int(sold.sum()), "reinstated": int(cured.sum()),
            "open": int((~cured & ~sold).sum()), "postings": len(ps)}
    # the clock a sale is timed on: the default-interest postings a case carries, and the days from default to the
    # sale proceeds' posting
    din_n = ps[ps["code"] == "DIN"].groupby("case_id").size().reindex(cs["case_id"].values).fillna(0).values
    slp = ps[ps["code"] == "SLP"].groupby("case_id")["posting_date"].max().reindex(cs["case_id"].values)
    days = (pd.to_datetime(slp.values, format="%Y-%m-%d") - pd.to_datetime(cs["default_date"].values,
                                                                           format="%Y-%m-%d")).days.values
    extra = {"din_postings": din_n.astype(int), "sale_days": np.where(sold, days, np.nan)}
    return cases, info, extra


def read_carried(target):
    """the allowance each book carries before the review, AUD million, from Group Finance's schedule: the rows whose
    first cell is a book code, the amount the first number on the row"""
    from openpyxl import load_workbook
    wb = load_workbook(os.path.join(target, FILES["carried"]), data_only=True, read_only=True)
    out = {}
    keys = ["voo", "fhb", "con", "inv", "rur", "est"]
    for ws in wb.worksheets:
        for row in ws.iter_rows(values_only=True):
            if not row or not isinstance(row[0], str):
                continue
            code = row[0].strip().upper()
            if code in BOOK_CODE:
                nums = [x for x in row[1:] if isinstance(x, (int, float)) and not isinstance(x, bool)]
                assert nums, "no amount on the %s row" % code
                out[keys[BOOK_CODE.index(code)]] = float(nums[0]) / 1e6
    wb.close()
    assert sorted(out) == sorted(keys), out
    return out


# ------------------------------------------------------------------------------------------------- the arrays
def build(target):
    """(Wf, Wp, P, info): the loan-month arrays twice, Wf with transitions only (a settlement month is no
    transition) and Wp with every month-end state; P the rates and index; info the counts the write-up states"""
    R = read_register(target)
    n = R.n
    P = NS()
    P.RATE = read_rates(target)
    P.DOSE = np.array([pmt(r) / (r / 1200.0) - 1.0 for r in P.RATE])
    P.LIX = read_index(target)
    tp, info = read_tape(target, R)
    info.update(io_instruction(tp, R))
    S, D, i2 = read_ledger(target, R)
    info.update(i2)
    tval, vrec, pairs, i3 = read_valuations(target, R)
    info.update(i3)
    cases, i4, case_extra = read_recoveries(target, R)
    info.update(i4)
    info["register_loans"] = n

    shape = (T + 1, n)
    PRES = np.zeros(shape, bool)
    EV = np.zeros(shape, np.int8)
    BAL = np.zeros(shape)
    INST = np.zeros(shape)
    ADV = np.zeros(shape)
    ARR = np.zeros(shape)
    GAIN = np.zeros(shape, np.float32)
    t, j = tp["t"].values, tp["j"].values
    assert (t >= 0).all() and (t <= T).all()
    PRES[t, j] = True
    EV[t, j] = tp["ev"].values
    BAL[t, j] = tp["sched_balance"].values
    INST[t, j] = tp["instalment_due"].values
    ADV[t, j] = tp["instalments_in_advance"].values
    ARR[t, j] = tp["arrears_amt"].values
    svp = R.typ[j] == 0
    g = np.where(svp, tp["repayment_instruction"].values / tp["instalment_due"].values - 1.0, 0.0)
    GAIN[t, j] = np.where(np.abs(g) < 5e-5, 0.0, g)
    STP = np.zeros(shape, bool)
    STP[S["t"].values, S["j"].values] = True
    RED = np.zeros(shape, bool)
    RDW = np.zeros(shape)
    RED[D["t"].values, D["j"].values] = True
    RDW[D["t"].values, D["j"].values] = D["amount"].values
    if MISHANDLE:                                           # a mishandled read keeps going where the files disagree
        STP &= PRES
        RED &= PRES
    assert not (STP & ~PRES).any(), "a missed instalment on a month with no tape row"
    assert not (RED & ~PRES).any(), "a redraw on a month with no tape row"
    tt = np.arange(T + 1)[:, None]
    ORIG = PRES & (tt == R.o[None, :])
    assert not (STP & ORIG).any() and not (RED & ORIG).any()

    B = np.zeros(shape, np.float32)
    D_ = np.zeros(shape, np.int16)
    PRE_S = np.zeros(shape, bool)
    PRE_D = np.zeros(shape, np.int16)
    PRE_B = np.zeros(shape, np.float32)
    NSW = np.zeros(shape, bool)
    RSW = np.zeros(shape, bool)
    ELG = np.zeros(shape, bool)
    TRANS = PRES & ~ORIG & (tt >= 1)
    for s in range(T + 1):
        if s >= 1:
            carry = PRES[s] & PRES[s - 1]
            PRE_S[s] = np.where(carry, STP[s - 1], False)
            PRE_D[s] = np.where(carry, D_[s - 1], 0)
            PRE_B[s] = np.where(carry, B[s - 1], 0.0)
        inst = np.where(INST[s] > 0, INST[s], 1.0)
        b = np.where(ADV[s] > 0, ADV[s], -ARR[s] / inst)
        # a discharged loan's row carries no balance: its month is rebuilt from the repayments the ledger shows
        pb = PRE_B[s].astype(float)
        rule = np.where(STP[s], pb - 1.0, np.where(pb < 0, np.minimum(pb + CATCH, 0.0), pb + GAIN[s]))
        rule = np.where(RED[s], pb + GAIN[s] - RDW[s] / inst, rule)
        rule = np.minimum(rule, CAP)
        out = PRES[s] & (EV[s] == 2)
        B[s] = np.where(out, rule, np.where(PRES[s], b, 0.0))
        D_[s] = np.where(STP[s], np.where(PRE_S[s], PRE_D[s] + 1, 1), 0)
        NSW[s] = TRANS[s] & STP[s] & ~PRE_S[s]
        RSW[s] = TRANS[s] & ~STP[s] & PRE_S[s]
        ELG[s] = TRANS[s] & ~STP[s] & (PRE_B[s] >= 0) & (PRE_B[s].astype(float) + GAIN[s] > 1e-9)

    # the standing over-payers: a variable loan whose repayment instruction, in some month on the tape, sat more than
    # two cents above the instalment due and more than two cents from the highest instalment due the tape had shown
    # for the loan up to that month (an instruction left where an earlier, higher instalment had set it is no habit)
    INSTR = np.zeros(shape)
    INSTR[t, j] = tp["repayment_instruction"].values
    HI = np.maximum.accumulate(INST, axis=0)
    gap = np.minimum(INSTR - INST, np.abs(INSTR - HI))
    gap = np.where(PRES & (R.typ == 0)[None, :] & ~np.isnan(gap), gap, -np.inf)
    over_gap = gap.max(axis=0)                              # the widest line at which the loan still over-pays
    over = over_gap > OVER_CENTS

    L = {"book": R.book, "typ": R.typ, "grade": R.grade, "vf": over, "over_gap": over_gap, "vol": np.zeros(n),
         "keep": np.zeros(n, bool),
         "o": R.o, "ioend": R.ioend, "pcl": R.pcl, "L0": R.L0, "tval": tval, "vrec": vrec}
    L["dose"] = np.where(R.typ == 2, P.DOSE[np.clip(R.ioend, T0, T + H) - T0], 0.0)
    assert (tval[np.unique(np.r_[j, cases[:, 0].astype(int)])] > -9999).all(), "a loan with no valuation"

    def make(life_mask):
        W = NS()
        W.n = n
        W.LIFE = np.where(life_mask, np.arange(n)[None, :], -1).astype(np.int32)
        W.STP, W.D, W.B, W.EV = STP, D_, B, EV
        W.NSW, W.RSW, W.RED = NSW, RSW, RED
        W.PRE_S, W.PRE_D, W.PRE_B = PRE_S, PRE_D, PRE_B
        W.GAIN, W.ELG, W.BAL = GAIN, ELG, BAL
        W.L = L
        W.cases = cases
        W.case_extra = case_extra
        W.pairs = pairs
        W.ORIG = ORIG
        return W
    Wf = make(TRANS | (PRES & ~ORIG & (tt == 0)))
    Wp = make(PRES)
    info["settlement_rows"] = int(ORIG.sum())
    info["register"] = R
    info["redraw_amount"] = RDW
    return Wf, Wp, P, info


if __name__ == "__main__":
    import time
    t0 = time.time()
    tgt = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(HERE), "target")
    Wf, Wp, P, info = build(tgt)
    print({k: v for k, v in info.items() if not isinstance(v, (NS, np.ndarray))})
    print("%.1f s" % (time.time() - t0))
