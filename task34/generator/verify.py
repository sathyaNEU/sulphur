"""The independent verifier: reads only the bundle (target/ and the two golden files), on its own code path (pandas
for the files, statsmodels for the hazard), recomputes every graded figure, the lines, the set, the panel and the
importer-over-exporter check, and compares them with figures.json and the goldens.

    python3 task34/generator/verify.py
"""
import csv
import json
import os
import sys

import numpy as np
import pandas as pd
import statsmodels.api as sm

HERE = os.path.dirname(os.path.abspath(__file__))
TASK = os.path.dirname(HERE)
TGT = os.path.join(TASK, "target")
GOLD = os.path.join(TASK, "golden")
FIG = json.load(open(os.path.join(HERE, "figures.json")))
BOOKS = ["ED", "ND", "TB", "AS", "GR", "OP"]
KEY = {"ED": "east", "ND": "north", "TB": "trade", "AS": "agri", "GR": "green", "OP": "online"}
FAILS = []


def ok(name, cond, detail=""):
    print("%s  %-64s %s" % ("PASS" if cond else "FAIL", name, detail))
    if not cond:
        FAILS.append(name)


def months(s):
    """Months after January 2019 of a dd/mm/yyyy or ISO date."""
    d = pd.to_datetime(s.where(~s.str.contains("/"), None), format="%Y-%m-%d")
    d2 = pd.to_datetime(s.where(s.str.contains("/"), None), format="%d/%m/%Y")
    d = d.fillna(d2)
    return ((d.dt.year - 2019) * 12 + d.dt.month - 1).astype(int)


def load():
    reg = pd.read_csv(os.path.join(TGT, "loan_register.csv"), dtype=str, keep_default_na=False)
    base = reg[reg["former_loan_no"] == ""].copy()
    base["o"] = months(base["written"])
    base["bk"] = base["book"].map(BOOKS.index)
    base["gr"] = base["risk_grade"].map({"A": 0, "B": 1, "C": 2})
    base["p_app"] = base["approval_rate_pct"].astype(float) / 100.0
    first = dict(zip(reg.loc[reg["former_loan_no"] != "", "loan_no"], reg.loc[reg["former_loan_no"] != "",
                                                                             "former_loan_no"]))
    led = pd.read_csv(os.path.join(TGT, "loan_month_ledger_2019_2026.csv"), dtype=str)
    led = led.drop_duplicates(["loan_no", "month_end"], keep="first")
    led["loan"] = led["loan_no"].map(lambda k: first.get(k, k))
    led["t"] = months(led["month_end"])
    led["dpd"] = led["days_past_due"].astype(int)
    led["st"] = led["status"].replace({"C": "CUR", "A": "ARR", "D": "DEF", "W": "WOF", "P": "PDO", "M": "MAT",
                                       "T": "TRF"})
    led["bal"] = led["sched_balance_nzd"].astype(float)
    led["is_def"] = led["st"].isin(["DEF", "WOF"]) | (led["dpd"] >= 90)
    fdef = led[led["is_def"]].groupby("loan")["t"].min()
    led["tdef"] = led["loan"].map(fdef).fillna(10 ** 6).astype(int)
    lm = led[led["t"] <= led["tdef"]].copy()                     # loan-months at risk: to the default month
    lm["y"] = (lm["t"] == lm["tdef"]).astype(float)
    lm = lm.merge(base[["loan_no", "o", "bk", "gr", "customer_no"]], left_on="loan", right_on="loan_no", how="left")
    lm["age"] = lm["t"] - lm["o"]
    # performing at 31 December 2026: a December 2026 row that is neither a default, a payout nor a maturity
    dec = led[(led["t"] == 95) & ~led["st"].isin(["DEF", "WOF", "PDO", "MAT"]) & (led["tdef"] > 95)]
    perf = base.merge(dec[["loan", "bal"]], left_on="loan_no", right_on="loan")
    pay = led[led["st"] == "PDO"]["loan"].nunique()
    # shares from the relationship summary
    fl = pd.read_csv(os.path.join(TGT, "business_relationship_summary_quarterly.csv"),
                     dtype={"customer_no": str})
    yq = fl["quarter"].str.split("-Q", expand=True).astype(int)
    fl["q"] = (yq[0] - 2019) * 4 + yq[1] - 1
    fl["last"] = fl.groupby("customer_no")["q"].transform("max")
    fl = fl[fl["q"] > fl["last"] - 4]
    fx = fl["currency"] != "NZD"
    g = fl.assign(fr=fl["receipts_nzd"].where(fx, 0.0), fp=fl["payments_nzd"].where(fx, 0.0)).groupby("customer_no")[
        ["receipts_nzd", "payments_nzd", "fr", "fp"]].sum()
    share = (g["fr"] / g["receipts_nzd"] - g["fp"] / g["payments_nzd"]).to_dict()
    twi = pd.read_csv(os.path.join(TGT, "trade_weighted_index_2000_2026.csv"))["twi_index"].to_numpy()
    FX = np.concatenate([twi, np.full(12, twi[-1])])          # the whole published history, 2027 held
    return lm, perf, pay, share, FX


def fxd(FX, t):
    """The index's log move from 18 to 6 months back, read on the published history (month 0 is January 2019)."""
    t = np.asarray(t) + (len(FX) - 108)
    return np.log(FX[t - 6] / FX[t - 18])


def design(bk, gr, ab, yr, x, nb):
    cols = [np.ones(len(bk))]
    cols += [(bk == j).astype(float) for j in range(1, 6)]
    cols += [(gr == j).astype(float) for j in (1, 2)]
    cols += [(ab == j).astype(float) for j in range(1, nb)]
    cols += [(yr == j).astype(float) for j in range(1, 8)]
    cols.append(np.where((bk >= 2) & (bk <= 3), x, 0.0))
    return np.column_stack(cols)


def main():
    lm, perf, pay, share, FX = load()
    lm["e"] = np.where(lm["bk"].isin([2, 3]), lm["customer_no"].map(share).fillna(0.0), 0.0)
    lm["eb"] = (np.round(lm["e"] * 10).astype(int) + 10)
    nb = 20
    lm["ab"] = np.minimum(lm["age"] // 3, nb - 1)
    lm["yr"] = lm["t"] // 12
    out_flood = ((lm["bk"] == 0) & (lm["t"] >= 85)) | ((lm["bk"] == 1) & (lm["t"] >= 48))
    lm["ex"] = lm["e"] * fxd(FX, lm["t"].to_numpy())
    base = lm[~out_flood].groupby(["bk", "gr", "ab", "yr", "t", "eb"]).agg(n=("y", "size"), y=("y", "sum"),
                                                                          ex=("ex", "mean")).reset_index()
    X = design(base["bk"].to_numpy(), base["gr"].to_numpy(), base["ab"].to_numpy(), base["yr"].to_numpy(),
               base["ex"].to_numpy(), nb)
    fit = sm.GLM(base["y"].to_numpy(), X, family=sm.families.Poisson(), offset=np.log(base["n"].to_numpy())).fit(
        tol=1e-12, maxiter=100)
    beta = fit.params
    q = pay / len(lm)
    ok("V1 the early repayment rate a month", abs(100 * q - FIG["panel"]["early payout a month pct"]) < 1e-6,
       "%.4f per cent" % (100 * q))
    ok("V2 loan-months at risk and defaults", len(lm) == FIG["panel"]["loan-months at risk"] and int(lm["y"].sum())
       == FIG["panel"]["defaults 2019 to 2026"], "%d, %d" % (len(lm), int(lm["y"].sum())))
    # the floods: observed over expected by months since each
    oe = {}
    for bk, ev in ((0, 85), (1, 48)):
        d = lm[(lm["bk"] == bk) & (lm["t"] >= ev)]
        mu = np.exp(design(d["bk"].to_numpy(), d["gr"].to_numpy(), d["ab"].to_numpy(), d["yr"].to_numpy(),
                           np.zeros(len(d)), nb) @ beta)
        m = (d["t"] - ev).to_numpy()
        oe[bk] = (np.bincount(m, weights=d["y"].to_numpy()), np.bincount(m, weights=mu))
    (Oe, Ee), (On, En) = oe[0], oe[1]
    k3 = np.ones(3) / 3
    rn = np.convolve(On, k3, "same") / np.convolve(En, k3, "same") - 1.0
    A = (Oe.sum() - Ee.sum()) / np.sum(Ee * rn[:len(Oe)])
    mm = np.arange(18, len(On))
    okm = rn[mm] > 0
    sl, ic = np.polyfit(mm[okm], np.log(rn[mm][okm]), 1, w=np.sqrt(En[mm][okm]))
    ok("V3 the Eastern scale on the Northern profile", abs(A - FIG["step 1"]["scale"]) < 1e-4, "%.4f" % A)
    t27 = np.arange(96, 108)
    mult = {0: 1.0 + A * rn[np.clip(t27 - 85, 0, len(rn) - 1)], 1: 1.0 + np.exp(ic + sl * (t27 - 48))}
    lines, rates = {}, {}
    for code in BOOKS:
        bk = BOOKS.index(code)
        p = perf[perf["bk"] == bk]
        o = p["o"].to_numpy()
        e = p["customer_no"].map(share).fillna(0.0).to_numpy() if bk in (2, 3) else np.zeros(len(p))
        H = np.zeros((len(p), 12))
        for k, t in enumerate(t27):
            age = t - o
            ab = np.minimum(np.clip(age, 0, None) // 3, nb - 1)
            Xk = design(np.full(len(p), bk), p["gr"].to_numpy(), ab, np.full(len(p), 7), e * fxd(FX, t), nb)
            H[:, k] = np.where((age >= 0) & (age < 60), np.exp(Xk @ beta), 0.0)
        if bk in mult:
            H = H * mult[bk][None, :]
        s, pd_ = np.ones(len(p)), np.zeros(len(p))
        for k in range(12):
            pd_ += s * H[:, k]
            s *= np.clip(1.0 - H[:, k] - q * (H[:, k] > 0), 0, 1)
        bal = p["bal"].to_numpy()
        rates[code] = 100.0 * float(np.sum(bal * pd_) / np.sum(bal))
        lines[code] = 150.0 * float(np.sum(bal * p["p_app"].to_numpy()) / np.sum(bal))
    for code in BOOKS:
        b = FIG["books"][KEY[code]]
        ok("V4 %s 2027 rate recomputed" % b["name"], abs(rates[code] - b["rate"]) < 0.002,
           "%.4f against %.4f" % (rates[code], b["rate"]))
        ok("V5 %s line recomputed" % b["name"], abs(lines[code] - b["line"]) < 1e-6, "%.4f" % lines[code])
    call = [FIG["books"][KEY[c]]["name"] for c in BOOKS if rates[c] > lines[c]]
    ok("V6 the set recomputed", call == FIG["call"], ", ".join(call))
    ok("V7 performing loans and balance", len(perf) == FIG["panel"]["performing loans"] and abs(
        perf["bal"].sum() / 1e6 - FIG["panel"]["performing balance NZD m"]) < 1e-6,
       "%d loans, NZD %.1f million" % (len(perf), perf["bal"].sum() / 1e6))
    # the importer-over-exporter check, observed, in the business books' 2022 loan-months
    d = lm[lm["bk"].isin([2, 3]) & (lm["yr"] == 3)]
    imp, exp_ = d[d["e"] < -0.4], d[d["e"] > 0.4]
    obs = (imp["y"].sum() / len(imp)) / (exp_["y"].sum() / len(exp_))
    ok("V8 importers over exporters, 2022, observed (loan-month grain)",
       abs(obs - FIG["step 2"]["importer over exporter 2022 observed"]) < 0.0005, "%.3f" % obs)
    # the goldens read back
    with open(os.path.join(GOLD, "book_staging_2026-12-31.csv"), newline="") as f:
        rows = list(csv.DictReader(f))
    ok("V9 the golden CSV's rates are the recomputed ones at two decimals",
       all(abs(float(r["default_rate_2027_pct"]) - rates[r["book_code"]]) <= 0.0051 for r in rows))
    ok("V10 the golden CSV's lines are the recomputed ones at two decimals",
       all(abs(float(r["line_pct"]) - lines[r["book_code"]]) <= 0.0051 for r in rows))
    from openpyxl import load_workbook
    ws = load_workbook(os.path.join(GOLD, "lifetime_staging_review_2026-12-31.xlsx"), read_only=True).worksheets[0]
    top = [r for r in ws.iter_rows(min_row=5, max_row=10, values_only=True)]
    ok("V11 the workbook's first sheet carries the recomputed rates", all(
        abs(r[2] - rates[r[1]]) <= 0.0051 for r in top), "%d rows" % len(top))
    print("%d failing" % len(FAILS))
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
