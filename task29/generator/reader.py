"""The cut pack read back into the arrays core.py's estimators take, from the shipped files alone: the first
applications in the reference window, both loan books, the Credit Hub's decisions by underwriter (a reissued id told
apart by the rota's start dates), the investigations register and the customers evidenced twice. Nothing here reads
the world; the verifier and the results run on what this returns."""
import os
import sys

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import core  # noqa: E402

CH_NAME = ["BRANCH", "ONLINE", "BROKER", "COMPARISON", "MOTOR DEALER", "RETAIL PARTNER"]
TYPE_ORDER = ["BROKER", "COMPARISON SITE", "MOTOR DEALER", "RETAIL PARTNER"]


def _num(ids):
    """Application numbers with or without the channel prefix of the March 2025 release."""
    s = pd.Series(ids, dtype=str)
    return s.str.replace(r"^[A-Z]{2}-", "", regex=True).astype(np.int64).to_numpy()


def read(target):
    p = lambda f: os.path.join(target, f)  # noqa: E731
    app = pd.read_csv(p("applications_2024_2025.csv"), dtype=str, keep_default_na=False)
    app["no"] = _num(app["application_id"])
    rep = app[app["decision_route"] == "REPEAT INSIDE 120 DAYS"].reset_index(drop=True)
    fa = app[app["decision_route"] != "REPEAT INSIDE 120 DAYS"].reset_index(drop=True)
    n = len(fa)
    pos = pd.Series(np.arange(n), index=fa["no"].to_numpy())
    ch = fa["channel"].map({c: i for i, c in enumerate(CH_NAME)}).to_numpy().astype(int)
    score = fa["application_score"].astype(int).to_numpy()
    band = np.where(score >= 620, 2, np.where(score >= 560, 1, 0))
    sband = np.where(score >= 680, 2, np.where(score >= 620, 1, 0))
    inc = fa["net_monthly_income_cad"].astype(float).to_numpy()
    debt = fa["monthly_debt_service_cad"].astype(float).to_numpy()
    dti_rec = debt / inc
    rec_pass = dti_rec <= core.CAP
    linked = fa["linked_applications"].astype(int).to_numpy()
    kg = np.where(linked >= 4, 3, np.where(linked >= 2, 2, np.where(linked == 1, 1, 0)))

    # who evidenced the income: the hub, a branch, or the introducer on the register (grouped by type)
    reg = pd.read_csv(p("introducer_register.csv"), dtype=str, keep_default_na=False)
    reg["t"] = reg["introducer_type"].map({t: i for i, t in enumerate(TYPE_ORDER)})
    reg = reg.sort_values(["t", "introducer_id"], kind="stable").reset_index(drop=True)
    idx_of = {iid: 2 + k for k, iid in enumerate(reg["introducer_id"])}
    counts = reg["t"].value_counts().sort_index().to_numpy()
    edges = np.concatenate([[2], 2 + np.cumsum(counts)])
    types = [(int(edges[k]), int(edges[k + 1])) for k in range(4)]
    nsrc = int(edges[-1])

    def src_of(frame):
        ev = frame["income_evidenced_by"].to_numpy()
        out = np.where(ev == "CREDIT HUB", core.SRC_HUB, np.where(ev == "BRANCH", core.SRC_BRANCH, -1))
        m = out < 0
        out[m] = frame["introducer_id"].iloc[np.flatnonzero(m)].map(idx_of).to_numpy()
        return out.astype(int)
    src = src_of(fa)
    intro = src >= 2
    booked = (fa["final_status"] == "BOOKED").to_numpy()
    isref = (band == 1) & core.REFER[ch]

    # the standard loan book: the doubled month kept once, the default flag rebuilt from days past due
    la = pd.read_csv(p("loan_accounts.csv"), dtype=str, keep_default_na=False)
    loan_rows = len(la)
    la = la.drop_duplicates()
    li = pos[la["application_ref"].astype(np.int64).to_numpy()].to_numpy()
    dcols = [c for c in la.columns if c.startswith("dpd_m")]
    dpd = la[dcols].replace("", "0").astype(int).to_numpy()
    bad = np.zeros(n, bool)
    bad[li] = (dpd >= 90).any(axis=1)
    t = np.zeros(n, int)
    paid = la["instalments_paid_before_default"].replace("", "-1").astype(int).to_numpy()
    t[li] = np.where(paid >= 0, np.minimum(paid, 6), 0)
    acct_pos = pd.Series(li, index=la["account_id"].to_numpy())
    in_book = np.zeros(n, bool)
    in_book[li] = True

    # the Credit Hub's decisions by underwriter; an id reissued after a leaver is two people, told apart by the
    # rota's start in the role
    hub = pd.read_csv(p("hub_decisions.csv"), dtype=str, keep_default_na=False)
    rota = pd.read_csv(p("underwriter_rota.csv"), dtype=str, keep_default_na=False)
    people = rota.groupby(["credit_hub", "underwriter_id", "in_role_since"], sort=True).size().reset_index()
    people["hubk"] = (people["credit_hub"] == "MONCTON").astype(int)
    people = people.sort_values(["hubk", "underwriter_id", "in_role_since"], kind="stable").reset_index(drop=True)
    hi = pos[hub["application_ref"].astype(np.int64).to_numpy()].to_numpy()
    alloc_day = hub["allocated_utc"].str.slice(0, 10).to_numpy()
    who = np.full(len(hub), -1)
    for k, r in people.iterrows():
        m = (hub["underwriter_id"].to_numpy() == r["underwriter_id"])
        later = people[(people["underwriter_id"] == r["underwriter_id"]) &
                       (people["in_role_since"] > r["in_role_since"])]["in_role_since"]
        m &= alloc_day >= r["in_role_since"]
        if len(later):
            m &= alloc_day < later.min()
        who[m] = k
    assert (who >= 0).all()
    uw = np.full(n, -1)
    uw[hi] = who
    approved = np.zeros(n, bool)
    approved[hi] = (hub["decision"] == "APPROVE").to_numpy()
    uwhub = people["hubk"].to_numpy()

    # the starter book
    st = pd.read_csv(p("starter_loans.csv"), dtype=str, keep_default_na=False)
    si = pos[st["application_ref"].astype(np.int64).to_numpy()].to_numpy()
    cb, cb_bad, cb_arr = np.zeros(n, bool), np.zeros(n, bool), np.zeros(n, bool)
    cb[si] = True
    cb_bad[si] = (st["default_12m"] == "Y").to_numpy()
    cb_arr[si] = (st["arrears_2plus_ever"] == "Y").to_numpy()

    # the investigations register
    fi = pd.read_csv(p("fraud_investigations.csv"), dtype=str, keep_default_na=False)
    ii = acct_pos[fi["account_id"].to_numpy()].to_numpy()
    investigated, confirmed = np.zeros(n, bool), np.zeros(n, bool)
    investigated[ii] = True
    confirmed[ii] = (fi["outcome"] == "CONFIRMED APPLICATION FRAUD").to_numpy()

    # customers evidenced twice inside 120 days by two sources
    first = pos[rep["repeat_of"].astype(np.int64).to_numpy()].to_numpy()
    pa, pb = src[first], src_of(rep)
    gap = np.log(inc[first]) - np.log(rep["net_monthly_income_cad"].astype(float).to_numpy())
    keep = pa != pb

    return dict(n=n, ch=ch, score=score, band=band, sband=sband, dti_rec=dti_rec, rec_pass=rec_pass, src=src,
                intro=intro, kg=kg, booked=booked, isref=isref, bad=bad, t=t, in_book=in_book, uw=uw,
                approved=approved, uwhub=uwhub, tau=np.zeros(len(people)), cb=cb, cb_bad=cb_bad, cb_arr=cb_arr,
                investigated=investigated, confirmed=confirmed, declined=isref & rec_pass & ~approved & (uw >= 0),
                pa=pa[keep], pb=pb[keep], gap=gap[keep], pfirst=rec_pass[first][keep],
                phalf=(rep["no"].to_numpy() % 2 == 1)[keep], half=(fa["no"].to_numpy() % 2 == 1), nsrc=nsrc,
                types=types, n_pairs_all=len(rep), people=people, frame=fa, linked=linked, loan_rows=loan_rows,
                src_ids=list(reg["introducer_id"]), src_types=list(reg["introducer_type"]))
