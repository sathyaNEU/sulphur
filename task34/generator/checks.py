"""The generator's assertions on the cut pack (dataset-generation sections 7.1 and 11; determinism-check section 4):
the input gates; the pack read back against the world it was cut from (every stop, resume, redraw, exit, valuation
and recovery outcome); the process and realism checks on each file; every row of the design note's semantic fork
table under its own id (SF1 to SF19); the bar block (R1 to R7, with R2's golden rerun once per Layer 1 item
mishandled); the graded figures in their bands, the call's margins and the factorial; the pack's figures inside the
bands core.py printed on the world; the golden files against figures.json. Reads target/, golden/, figures.json,
effort.json, metadata.json, submission.md and DESIGN_NOTE.md. Exit 1 on any FAIL.

    python3 task34/generator/checks.py
"""
import json
import os
import re
import sqlite3
import subprocess
import sys
import time

os.environ.setdefault("VECLIB_MAXIMUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
import numpy as np  # noqa: E402
import openpyxl  # noqa: E402
import pandas as pd  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import core  # noqa: E402
import deliver  # noqa: E402
import reader  # noqa: E402
import render  # noqa: E402
import results  # noqa: E402

TASK = os.path.dirname(HERE)
ROOT = os.path.dirname(TASK)
TARGET = os.path.join(TASK, "target")
GOLDEN = os.path.join(TASK, "golden")
F = json.load(open(os.path.join(HERE, "figures.json"), encoding="utf-8"))
E = json.load(open(os.path.join(HERE, "effort.json"), encoding="utf-8"))
META = json.load(open(os.path.join(TASK, "metadata.json"), encoding="utf-8"))
SUB = open(os.path.join(TASK, "submission.md"), encoding="utf-8").read()
NOTE = open(os.path.join(TASK, "DESIGN_NOTE.md"), encoding="utf-8").read()
BOOKS, IO_BOOKS, NAME = results.BOOKS, results.IO_BOOKS, results.NAME
PRE = {"pd_pi": BOOKS, "pd_io": IO_BOOKS, "sev": BOOKS}
STEP_OF = {"pd_pi": "1", "pd_io": "2", "sev": "3"}
GOLD_LETTERS = F["call_letters"]
GAPS, ORGS = [], []
# the distinctive words of real Australian lenders, aggregators, brokers and valuers (H21); geography is texture
REAL_ORGS = ["connective", "bluestone", "la trobe", "latrobe", "hume", "pepper", "resimac", "firstmac", "liberty",
             "afg", "finsure", "loan market", "aussie", "mortgage choice", "herron todd", "opteon", "corelogic",
             "proptrack", "valocity", "westpac", "commonwealth", "anz", "nab", "bendigo", "suncorp", "ing",
             "macquarie", "heritage", "newcastle permanent", "greater bank", "beyond bank", "bank australia",
             "teachers mutual", "police bank", "defence bank", "plan australia", "vow", "outsource", "nexus",
             "smartline", "yellow brick", "astute", "lendi", "athena", "bankwest", "st george", "bank of melbourne",
             "ubank", "amp", "me bank", "mystate", "auswide", "people's choice", "great southern", "rams", "keystart",
             "homestart", "prd", "savills", "cbre", "jll", "knight frank", "colliers", "lendwise", "loanworks"]
FAILS, COUNT = [], [0]
T = reader.T


def check(label, cond, detail=""):
    COUNT[0] += 1
    print("%s %s%s" % ("PASS" if cond else "FAIL", label, (" (%s)" % (detail,)) if detail != "" else ""))
    sys.stdout.flush()
    if not cond:
        FAILS.append(label)


def pdf_text(name):
    r = subprocess.run(["pdftotext", "-layout", os.path.join(TARGET, name), "-"], capture_output=True, text=True)
    return re.sub(r"\s+", " ", r.stdout)


def tf(x):
    return {NAME[b]: x[b] for b in x} if x and next(iter(x)) in NAME else x


def call_of(r, lo=0.8, hi=1.2):
    return "release" if r < lo else ("top up" if r > hi else "hold")


def letters(calls):
    return " ".join({"release": "r", "hold": "h", "top up": "t"}[c] for c in calls)


BAL_PI = {b: sum(l["balance"] for l in F["lines"] if l["book"] == NAME[b] and l["type"].startswith("Principal"))
          for b in BOOKS}
BAL_IO = {b: sum(l["balance"] for l in F["lines"] if l["book"] == NAME[b] and l["type"].startswith("Interest"))
          for b in BOOKS}
CARRIED = {b: F["carried_aud"][NAME[b]] for b in BOOKS}


def ecl_letters(p1, p2, sv):
    """the call from three steps' figures by book (keys short or named), on the schedule lines' own balances"""
    g = lambda d, b: d.get(b, d.get(NAME[b], 0.0))
    ratio = {b: (BAL_PI[b] * g(p1, b) + BAL_IO[b] * g(p2, b)) * g(sv, b) / 1e4 / CARRIED[b] for b in BOOKS}
    return letters([call_of(ratio[b]) for b in BOOKS]), ratio


def in_band(pre, b, v):
    lo, hi = F[pre + "_band"][NAME[b]]
    return lo <= v <= hi


# ------------------------------------------------------------------------------------------------- the input gates
def inputs():
    files = sorted(os.listdir(TARGET))
    usable = [f for f in files if not f.startswith(".") and os.path.getsize(os.path.join(TARGET, f)) > 0]
    check("input: ten or more usable files, none empty", len(usable) >= 10 and usable == files, len(usable))
    cat = {".csv": "spreadsheet", ".xlsx": "spreadsheet", ".db": "database", ".pdf": "text"}
    cats = {cat.get(os.path.splitext(f)[1], "other") for f in usable}
    check("input: two or more file categories, every file in one", len(cats) >= 2 and "other" not in cats,
          sorted(cats))
    csvs = [f for f in usable if f.endswith(".csv")]
    rows = {f: sum(1 for _ in open(os.path.join(TARGET, f), "rb")) - 1 for f in csvs}
    pages = {f: os.path.getsize(os.path.join(TARGET, f)) / 4800.0 for f in csvs}   # 60 lines of 80 characters
    big = max(rows, key=rows.get)
    check("input: a CSV of 20,000 rows or more", rows[big] >= 20000, "%s, %d rows" % (big, rows[big]))
    second = max((f for f in csvs if f != big), key=lambda f: pages[f])
    check("input: a second CSV of 10 to 20 printed pages or more", pages[second] >= 10,
          "%s, about %d pages" % (second, pages[second]))
    dis = META.get("distractor_files", [])
    check("input: two or more distractors, each shipped", len(dis) >= 2 and all(d in usable for d in dis), dis)
    check("input: no distractor is read by the golden", not (set(dis) & set(reader.FILES.values())))
    bad = re.compile(r"distract|decoy|trap|unused|irrelevant|golden|answer|solution|advance|buffer|shock|conver|stale|"
                     r"synthetic|sample|test", re.I)
    check("input: no file name labels a distractor, a trap or a mechanism", not [f for f in usable if bad.search(f)])
    fm = META.get("files", {})
    miss = [f for f in usable if not (f in fm and all(fm[f].get(k) for k in ("covers", "pulled", "license", "source")))]
    check("input: metadata.json outside target/ with the as-of date, and coverage, source, pull date and license for "
          "every shipped file", bool(META.get("as_of")) and not miss and "metadata.json" not in files, miss)
    sheets = []
    for f in usable:
        if f.endswith(".xlsx"):
            wb = openpyxl.load_workbook(os.path.join(TARGET, f), read_only=True)
            sheets += ["%s:%s" % (f, s) for s in wb.sheetnames]
            wb.close()
    desc = re.compile(r"dictionar|readme|read me|notes|manifest|field guide|schema|about this|how to read|glossary", re.I)
    check("input: no dictionary, readme, notes or manifest file or sheet", not [x for x in usable + sheets
                                                                               if desc.search(x)], sheets)
    r = subprocess.run([sys.executable, os.path.join(ROOT, ".claude", "skills", "reduce-house-fixes", "scripts",
                                                     "audit_containers.py"), os.path.basename(TASK)],
                       capture_output=True, text=True, cwd=ROOT)
    check("input: every container through the house writers (audit_containers.py exit 0)", r.returncode == 0,
          (r.stdout.strip().splitlines() or ["no output"])[-1][:160])
    gold = sorted(os.listdir(GOLDEN))
    check("golden: exactly the two files the prompt asks for", gold == sorted(deliver.FILES.values()), gold)
    return usable


# ------------------------------------------------------------------------- the pack against the world it was cut from
def world():
    P = render.Pack()
    W = P.W
    Wf, Wp, PP, info = reader.build(TARGET)
    R = info["register"]
    pos = {x: i for i, x in enumerate(P.ids)}
    life_of = np.array([pos[x] for x in R.ids])
    check("world: the register holds every loan of the world once", len(set(life_of.tolist())) == R.n == len(P.ids),
          R.n)
    col = np.empty(R.n, int)
    col[life_of] = np.arange(R.n)
    bad = {k: 0 for k in ("STP", "EV", "NSW", "RSW", "RED", "ELG", "PRE_S", "B", "PRE_B", "GAIN", "D", "BAL", "PRES")}
    edge = {"B0": 0, "D_early": 0}
    n_cells = 0
    for t in range(0, T + 1):
        lf = W.LIFE[t]
        sl = np.where(lf >= 0)[0]
        c = col[lf[sl]]
        n_cells += len(sl)
        for nm in ("STP", "EV", "NSW", "RSW", "RED", "ELG", "PRE_S"):
            if t >= 1 or nm in ("STP", "EV"):
                bad[nm] += int((getattr(W, nm)[t][sl] != getattr(Wf, nm)[t][c]).sum())
        for nm, tol in (("B", 0.0051), ("PRE_B", 0.0051), ("GAIN", 1e-4)):
            if t == 0 and nm == "PRE_B":
                continue
            k = int((np.abs(getattr(W, nm)[t][sl].astype(float) - getattr(Wf, nm)[t][c].astype(float)) > tol).sum())
            if nm == "B" and t == 0:
                edge["B0"] += k
            else:
                bad[nm] += k
        k = int((W.D[t][sl] != Wf.D[t][c]).sum())
        if t >= 7:
            bad["D"] += k
        else:
            edge["D_early"] += k
        a = core.bal_of(W.L["L0"][lf[sl]], W.L["typ"][lf[sl]], W.L["o"][lf[sl]], W.L["ioend"][lf[sl]], t)
        out = W.EV[t][sl] == 2
        bad["BAL"] += int((np.abs(a - Wf.BAL[t][c])[~out] > 0.006).sum())
        bad["PRES"] += int((Wf.LIFE[t] >= 0).sum() != len(sl))
    check("world: every month stopped, and every stop's start and resume, read back from the ledger and the tape as "
          "the world made them (%d loan-months)" % n_cells, bad["STP"] + bad["NSW"] + bad["RSW"] + bad["PRE_S"] == 0,
          {k: bad[k] for k in ("STP", "NSW", "RSW", "PRE_S")})
    check("world: every default and payout read back as the world made it", bad["EV"] == 0, bad["EV"])
    check("world: every redraw and every month that adds to instalments in advance read back", bad["RED"] + bad["ELG"]
          == 0, {k: bad[k] for k in ("RED", "ELG")})
    check("world: instalments in advance and arrears at every month end from January 2022, and each loan's monthly "
          "gain, as the world held them", bad["B"] + bad["PRE_B"] + bad["GAIN"] == 0,
          {k: bad[k] for k in ("B", "PRE_B", "GAIN")})
    check("world: the tape's first month end differs only at its left edge (spells and balances begun before "
          "December 2021; under one loan in four hundred)", edge["B0"] <= 0.0025 * (W.LIFE[0] >= 0).sum(), edge)
    check("world: months stopped as the world counted them from July 2022, once spells begun before the tape's first "
          "month have run out", bad["D"] == 0, bad["D"])
    check("world: the scheduled balance of every performing loan-month to the cent, and the loans present each month",
          bad["BAL"] + bad["PRES"] == 0, {k: bad[k] for k in ("BAL", "PRES")})
    L = W.L
    lbad = {nm: int((L[nm][life_of] != Wf.L[nm])[(L["typ"][life_of] == 2) if nm == "ioend" else slice(None)].sum())
            for nm in ("book", "typ", "grade", "o", "ioend", "pcl", "tval")}
    on_tape = np.zeros(R.n, bool)
    on_tape[np.unique(np.where(Wf.LIFE >= 0)[1])] = True
    lbad["vf"] = int((L["vf"][life_of] != Wf.L["vf"])[on_tape].sum())
    check("world: every loan's book, product, grade, settlement, interest-only expiry, security class, latest "
          "valuation date and standing over-payment read back", sum(lbad.values()) == 0, lbad)
    vr = float(np.abs(L["vrec"][life_of] / Wf.L["vrec"] - 1).max())
    check("world: every latest valuation within its rendering to the nearest thousand (or five thousand)", vr < 0.005,
          "%.4f" % vr)
    C, Cp = W.cases, Wf.cases
    wc = {(int(l), int(t)): r for l, t, r in zip(C[:, 0], C[:, 1], C)}
    d = []
    for r in Cp:
        w = wc[(int(life_of[int(r[0])]), int(r[1]))]
        open_ = w[4] > T
        d.append([abs(w[2] - r[2]), 0 if open_ else abs(w[3] - r[3]), (61 if open_ else w[4]) != r[4],
                  0 if open_ else abs(w[5] - r[5]), 0 if open_ else abs(w[6] - r[6]), 0 if open_ else abs(w[7] - r[7]),
                  0 if open_ else abs(w[8] - r[8])])
    d = np.array(d, float).max(0)
    check("world: every recovery case read back (balance, cure, resolution month and costs to the cent, default "
          "interest to the dollar, proceeds and loss within their rendering to the nearest 500)",
          len(C) == len(Cp) and d[0] <= 0.005 and d[1] == 0 and d[2] == 0 and d[4] <= 0.006 and d[5] <= 0.5
          and d[3] <= 250 and d[6] <= 250.01, np.round(d, 3).tolist())
    pw = sorted((int(l), int(a), int(b)) for l, a, _, b, _ in W.pairs)
    pp = sorted((int(life_of[int(l)]), int(a), int(b)) for l, a, _, b, _ in Wf.pairs)
    check("world: every repeat valuation read back (%d)" % len(pp), pw == pp)
    base = 167                                              # December 2019, the index's base month (100)
    lix = float(np.abs(PP.LIX[:, :252] - (core.LIX[:, :252] - core.LIX[:, base:base + 1] + np.log(100))).max())
    check("world: both price index series read back within their two-decimal rendering", lix < 0.0002, "%.6f" % lix)
    check("world: the lending rate at every month read back", float(np.abs(PP.DOSE - core.DOSE).max()) < 1e-9)
    return Wf, Wp, PP, info


# ------------------------------------------------------------------------------------- the files, their process
def process(usable):
    tp = pd.read_csv(os.path.join(TARGET, reader.FILES["tape"]), dtype={
        "loan_id": str, "month_end": str, "book_cd": str, "product_cd": str, "dpd_band": str, "status_cd": str,
        "processed_at": str, "instalments_in_advance": str})
    cols = ["loan_id", "month_end", "book_cd", "product_cd", "sched_balance", "int_rate_pct", "instalment_due",
            "repayment_instruction", "instalments_in_advance", "arrears_amt", "dpd_band", "status_cd", "processed_at"]
    check("tape: the servicing system's columns and no others (no receipts, interest charged, principal, remaining "
          "term, stopped flag, months since, step-up, outcome flag or stage)", list(tp.columns) == cols,
          list(tp.columns))
    me = tp["month_end"]
    iso = me.str.match(r"^\d{4}-\d{2}-\d{2}$")
    dmy = me.str.match(r"^\d{2}/\d{2}/\d{4}$")
    tt = reader.t_of_any(me.values)
    days = me[dmy].str[0:2].astype(int)
    check("tape: month ends day-first before the July 2022 migration and ISO from it, every day-first day 28 or later "
          "so a month-first read fails loudly (R2)", bool((iso | dmy).all() and (tt[dmy.values] < render.MIGR_T).all()
                                                          and (tt[iso.values] >= render.MIGR_T).all()
                                                          and (days >= 28).all()))
    check("tape: 61 month ends, December 2021 to December 2026", sorted(set(tt.tolist())) == list(range(T + 1)))
    st = tp["status_cd"].values
    old = np.isin(st, ["A", "B", "R", "X"])
    check("tape: legacy status codes only before July 2022 and the platform's only from it, each on the code table",
          bool((tt[old] < render.MIGR_T).all() and (tt[~old] >= render.MIGR_T).all()
               and set(st) <= set(pd.read_csv(os.path.join(TARGET, reader.FILES["codes"]))["code"])))
    R = reader.read_register(TARGET)
    j = reader.key_of(R, tp["loan_id"].values)
    k = pd.DataFrame({"j": j, "t": tt, "s": tp["processed_at"].values})
    dup = k.duplicated(["j", "t"], keep=False)
    first = k[dup].sort_values(["j", "t", "s"]).groupby(["j", "t"]).head(1)
    last = k[dup].sort_values(["j", "t", "s"]).groupby(["j", "t"]).tail(1)
    check("tape: a loan-month repeats only in a rate-change month, the earlier row stamped before the month end and "
          "the later at the month-end batch (%d repeats)" % len(first),
          len(first) > 0 and set(first["t"]) <= set(render.RATE_MONTHS) and bool((first["s"].values < last["s"].values).all())
          and k[dup].groupby(["j", "t"]).size().max() == 2)
    check("tape: no month end after 31 December 2026 and no row processed after the pull (H16)",
          tt.max() == T and tp["processed_at"].max()[:10] <= META["as_of"], tp["processed_at"].max())
    adv = tp["instalments_in_advance"]
    advf = adv.astype(float)
    check("tape: instalments in advance a count to two decimals between 0 and 24 (SF12)",
          bool(adv.str.match(r"^\d+\.\d{2}$").all() and (advf >= 0).all() and (advf <= 24.0).all()))
    check("tape: instalments in advance held on the standard variable product only",
          bool((tp.loc[advf > 0, "product_cd"] == "SVP").all()))
    inst = tp["instalment_due"].astype(float).values
    unmet = tp["arrears_amt"].astype(float).values / np.where(inst > 0, inst, 1.0)
    band = np.select([unmet <= 1e-4, unmet <= 1 + 1e-4, unmet <= 2 + 1e-4, unmet < 3 - 1e-4], ["0", "1-30", "31-60",
                                                                                                "61-90"], "90+")
    perf = np.isin(st, ["A", "B", "CURR", "ARRS"])
    check("tape: the days-past-due band follows the instalments unmet once instalments in advance are applied, on "
          "every performing row (SF3: (c) is (a))", bool((band[perf] == tp["dpd_band"].values[perf]).all()),
          int((band[perf] != tp["dpd_band"].values[perf]).sum()))
    io = R.typ == 2
    exp = np.where(io, R.ioend, 9999)
    after = tt >= exp[j]
    check("tape: an interest-only loan keeps its product code after its interest-only period ends (SF8)",
          bool(after.sum() > 1000 and (tp["product_cd"].values[after] == "IOP").all()), int(after.sum()))
    check("tape: every row's book code is the register's for the loan (SF9)",
          bool((reader.norm_code(tp["book_cd"].values) == np.array(reader.BOOK_CODE)[R.book[j]]).all()))
    rg = R.df
    check("register: one row per loan, former identifiers on Eastlake loans only and each unique (SF9), no maturity "
          "date, contract term, loan-to-value or segment column",
          rg["loan_id"].is_unique and bool(((rg["former_loan_id"] != "") == (R.book == 5)).all())
          and rg.loc[rg["former_loan_id"] != "", "former_loan_id"].is_unique
          and not [c for c in rg.columns if re.search(r"matur|term|lvr|ltv|segment|loan_to", c, re.I)], len(rg))
    shown_old = ~tp["loan_id"].isin(R.index.index).values
    check("tape: Eastlake building-society numbers appear only before the July 2022 migration and only on Eastlake "
          "loans", bool((tt[shown_old] < render.MIGR_T).all() and (R.book[j[shown_old]] == 5).all()),
          int(shown_old.sum()))
    # performing population at the reporting date (SF2)
    k60 = k.assign(st=st, bal=tp["sched_balance"].astype(float).values, prod=tp["product_cd"].values)
    k60 = k60[k60["t"] == T].sort_values(["j", "s"]).groupby("j").tail(1)
    perf60 = k60[np.isin(k60["st"].values, ["CURR", "ARRS"])]
    check("tape: the loans performing at 31 December 2026 and their scheduled balance are the population the figures "
          "carry (SF2, SF5)", len(perf60) == F["r1_panel"]["performing_loans"]
          and abs(perf60["bal"].sum() - F["backup"]["counts"]["performing_balance"]) < 1.0,
          "%d loans, AUD %.2f" % (len(perf60), perf60["bal"].sum()))
    # the standing over-payers as the blocks word them, read off the tape with nothing from the reader (SF21)
    v = k.assign(prod=tp["product_cd"].values, inst=tp["instalment_due"].astype(float).values,
                 instr=tp["repayment_instruction"].astype(float).values)
    v = v[v["prod"].values == "SVP"].sort_values(["j", "t", "s"]).groupby(["j", "t"]).tail(1).sort_values(["j", "t"])
    v["hi"] = v.groupby("j")["inst"].cummax()
    perf_svp = set(perf60.loc[perf60["prod"].values == "SVP", "j"])
    counts = []
    bl = F["backup"]["over_payers"]["by_line"]
    for c in bl["dollars"]:
        habit = set(v.loc[(v["instr"] - v["inst"] > c) & ((v["instr"] - v["hi"]).abs() > c), "j"])
        counts.append(len(habit & perf_svp))
    check("SF21 the standing over-payers as worded, an instruction more than two cents above the instalment due and "
          "more than two cents from the highest instalment due the tape has shown for the loan, read off the tape: "
          "%s among the standard variable loans performing today at %s dollars, the reader's count at every line and "
          "the standing count at the rule's two cents" % (counts, ", ".join("%g" % d for d in bl["dollars"])),
          counts == bl["standing"] and counts[1] == F["backup"]["over_payers"]["standing"] and bl["dollars"][1] == 0.02,
          counts)
    # an interest-only loan's direct debit through its rises, conversions and cuts, read off the tape (SF24)
    u = k.assign(inst=tp["instalment_due"].astype(float).values, instr=tp["repayment_instruction"].astype(float).values)
    u = u[R.typ[u["j"].values] == 2].sort_values(["j", "t", "s"]).groupby(["j", "t"]).tail(1).sort_values(["j", "t"])
    uj, ut, ui = u["j"].values, u["t"].values, u["inst"].values
    nxt = (uj[1:] == uj[:-1]) & (ut[1:] == ut[:-1] + 1)
    due = np.abs(u["instr"].values - ui) <= 0.005
    rise, cut = nxt & (np.diff(ui) > 0.5), nxt & (np.diff(ui) < -0.5)
    conv = rise & (ut[1:] == R.ioend[uj[1:]])
    got = {"loan_months": len(u), "at_due": int(due.sum()), "rises": int(rise.sum()), "conversions": int(conv.sum()),
           "cuts": int(cut.sum()), "at_due_after": int((due[1:] & (rise | cut)).sum())}
    io_ = F["backup"]["io_instruction"]
    check("SF24 an interest-only loan's direct debit is its instalment due in every month the tape shows it, read off "
          "the tape: %d loan-months, %d rises (%d of them conversions) and %d cuts, the debit at the new instalment "
          "after every one; the reader's counts and step 2's sentence agree" % (
              got["loan_months"], got["rises"], got["conversions"], got["cuts"]),
          got["at_due"] == got["loan_months"] == io_["loan_months"] == io_["at_due"] and io_["below_due"] == 0
          and got["rises"] == io_["rises"] == io_["rises_at_due"] and got["cuts"] == io_["cuts"] == io_["cuts_at_due"]
          and got["conversions"] == io_["conversions"] == io_["conversions_at_due"] > 0
          and got["at_due_after"] == got["rises"] + got["cuts"]
          and "the direct debit moving to the new instalment" in SUB.split("### Independent step 2")[1].split("###")[0],
          got)
    del tp, k, k60, v, u

    lg = pd.read_csv(os.path.join(TARGET, reader.FILES["ledger"]), dtype=str, keep_default_na=False)
    code = lg["txn_code"].values
    amt = lg["amount_aud"].astype(float).values
    txn = lg["txn_id"].astype(np.int64).values
    by = pd.Series(np.arange(len(lg)), index=txn)
    rel = lg["related_txn_id"].values
    has = rel != ""
    tgt = by.reindex(rel[has].astype(np.int64)).values
    loan = reader.key_of(R, lg["account_no"].values)        # an Eastlake account under its old or new number
    acct = lg["account_no"].values
    ti = tgt.astype(int) if not np.isnan(tgt).any() else None
    straddle = int((acct[has] != acct[ti]).sum()) if ti is not None else -1
    check("ledger: every reversal and re-presentment points at an earlier posting on the same loan for the same amount "
          "(%d Eastlake re-presentments straddle the July 2022 re-key, the dishonour under the building-society number "
          "and its re-presentment under the bank's)" % straddle,
          ti is not None and bool((loan[has] == loan[ti]).all() and (np.abs(amt[has] - amt[ti]) < 0.005).all()
                                  and (lg["value_date"].values[ti] <= lg["value_date"].values[has]).all())
          and set(code[has]) == {"REV", "RPD", "RPC"} and 0 <= straddle <= 10)
    vd = np.array(lg["value_date"].tolist(), dtype="datetime64[D]")
    pdte = np.array(lg["posting_date"].tolist(), dtype="datetime64[D]")
    lag = np.busday_count(vd, pdte)
    rv = code == "REV"
    check("ledger: posting dates on or after value dates, within two business days, a reversal within a week (it is "
          "booked once the error is found)", bool((lag >= 0).all() and lag[~rv].max() <= 2 and lag[rv].max() <= 5),
          "%d to %d, reversals to %d" % (lag.min(), lag[~rv].max(), lag[rv].max()))
    rpc = int((code == "RPC").sum())
    check("ledger: dishonours re-presented and cleared are rare (R2: a misread one counts as a stop)", 0 < rpc <= 80,
          rpc)
    check("ledger: reversed postings and re-presented dishonours present (Layer 1)", int((code == "REV").sum()) > 50
          and int((code == "RPD").sum()) > 1000, "%d reversals, %d re-presented dishonours" % (
              (code == "REV").sum(), (code == "RPD").sum()))
    check("ledger: transaction identifiers unique and never a constant step", lg["txn_id"].is_unique
          and len(np.unique(np.diff(np.sort(txn)))) > 3)
    GAPS.append(("ledger transactions", np.diff(np.sort(txn))))
    del lg

    vr = pd.read_csv(os.path.join(TARGET, reader.FILES["valuations"]), dtype=str, keep_default_na=False)
    check("valuations: events only, no indexed value, valuation age or loan-to-value column",
          not [c for c in vr.columns if re.search(r"index|age|lvr|ltv|loan_to|current", c, re.I)], list(vr.columns))
    rep = vr.duplicated(["security_id", "valuation_date"], keep=False)
    same = vr[rep].groupby(["security_id", "valuation_date"])["valuation_amt"].nunique()
    check("valuations: same-day repeats under a new reference carry the first one's value (one event, Layer 1)",
          len(same) > 100 and bool((same == 1).all()) and vr["valuation_ref"].is_unique, len(same))
    GAPS.append(("valuation references", np.diff(np.sort(vr["valuation_ref"].str[1:].astype(np.int64).values))))
    vdate = pd.to_datetime(vr["valuation_date"], format="%d-%b-%Y")
    check("valuations: no valuation dated after 31 December 2026 (H16)", vdate.max() <= pd.Timestamp("2026-12-31"),
          str(vdate.max().date()))
    ORGS.extend(vr["valuer"].unique().tolist())
    check("valuations: valuations by many firms and models, of four types", vr["valuer"].nunique() > 5
          and set(vr["valuation_type"]) == {"Full", "Kerbside", "Desktop", "AVM"}, vr["valuer"].nunique())
    del vr

    con = sqlite3.connect("file:%s?mode=ro" % os.path.join(TARGET, reader.FILES["recoveries"]), uri=True)
    cs = pd.read_sql_query("SELECT * FROM recovery_case", con)
    ps = pd.read_sql_query("SELECT * FROM case_posting", con)
    ccols = [r[1] for t in ("recovery_case", "case_posting", "posting_type")
             for r in con.execute("PRAGMA table_info(%s)" % t)]
    con.close()
    check("recoveries: cases and postings only, no loss rate, case-level loss total or loss given default column",
          not [c for c in ccols if re.search(r"loss|lgd|rate|recovery_pct|shortfall", c, re.I)], ccols)
    GAPS.append(("case postings", np.diff(np.sort(ps["posting_id"].astype(np.int64).values))))
    last = max(cs["default_date"].max(), cs["closed_date"].dropna().max(), ps["posting_date"].max())
    check("recoveries: no case or posting dated after 31 December 2026 (H16)", last <= "2026-12-31", last)
    res = cs["resolution"].fillna("")
    openc = cs[res == ""]
    rc = (len(cs), int((res == "Mortgagee sale").sum()), len(openc))
    check("recoveries: %s cases since January 2019, %s mortgagee sales settled and %s open at the balance date, as "
          "the Build brief files them" % tuple("{:,}".format(x) for x in rc),
          rc == (F["backup"]["counts"]["cases"], F["backup"]["counts"]["sales_settled"],
                 F["backup"]["counts"]["open_cases"]) == (7266, 3199, 493), rc)
    od = pd.to_datetime(openc["default_date"])
    check("recoveries: every open case defaulted inside the 30 months before the balance date, and every older case is "
          "closed (SF11)", bool((od > pd.Timestamp("2024-06-30")).all()), str(od.min().date()))
    sold = cs[res == "Mortgagee sale"]
    gap = (pd.to_datetime(sold["closed_date"]).dt.to_period("M") - pd.to_datetime(sold["default_date"]).dt.to_period(
        "M")).apply(lambda x: x.n)
    check("recoveries: every mortgagee sale settled by the thirtieth month after default", bool((gap <= 30).all()),
          int(gap.max()))
    pc = ps[ps["case_id"].isin(sold["case_id"])].groupby("case_id")["posting_type"].apply(set)
    multi = pc[pc.apply(lambda s: {"SLP", "AGT", "LCI", "VAL", "LGL", "MKT"} <= s)]
    late = ps[ps["posting_type"] == "LCI"].groupby("case_id")["posting_date"].min()
    slp = ps[ps["posting_type"] == "SLP"].groupby("case_id")["posting_date"].max()
    both = late.index.intersection(slp.index)
    check("recoveries: every sale booked across its proceeds and five kinds of cost invoice, the final costs invoice "
          "posted after the proceeds", len(multi) == len(sold) == len(both) and bool((late.loc[both] > slp.loc[both]
                                                                                     ).all()), len(multi))
    check("recoveries: every case carries the loan's current number (the collections system re-keyed at migration)",
          bool(cs["loan_ref"].isin(R.index.index).all()))
    cdef = cs[pd.to_datetime(cs["default_date"]) >= pd.Timestamp("2022-01-01")]
    check("recoveries: a case for every default the tape records from January 2022, cured or not (SF10)",
          len(cdef) == F["backup"]["counts"]["defaults_on_tape"], "%d cases, %d defaults" % (
              len(cdef), F["backup"]["counts"]["defaults_on_tape"]))
    check("recoveries: reinstated defaults on file, half the resolved cases (SF10: a cure is a default at nil loss)",
          0.45 < F["backup"]["resolved"]["cure_share"] < 0.56, F["backup"]["resolved"]["cure_share"])

    flat = {k: round(float((g == 1).mean() / max((g == 5).mean(), 1e-9)), 2) for k, g in GAPS}
    check("identifiers: every sequence thins a shared one (gaps of one commoner than gaps of five), none a constant "
          "or flat step (H13)", all(v > 1.5 for v in flat.values()) and len(flat) == 3, flat)
    br = pd.read_csv(os.path.join(TARGET, "broker_commissions_2026.csv"), dtype=str)
    ORGS.extend(br["aggregator"].unique().tolist() + br["broker_firm"].unique().tolist())
    ORGS.extend(["Murray Plains Bank", "Eastlake Building Society"])
    near = [(o, w) for o in ORGS for w in REAL_ORGS if re.search(r"\b%s\b" % re.escape(w), o.lower())]
    check("names: no invented organisation (%d: the bank, the building society, valuers, aggregators, broker firms) "
          "carries the distinctive word of a real lender, aggregator or valuer (H21)" % len(set(ORGS)), not near,
          near[:5])
    rt = pd.read_csv(os.path.join(TARGET, reader.FILES["rates"]), dtype=str)
    check("rates: the standard variable rate at the reporting date 4.25 per cent (SF7)",
          float(rt.sort_values("effective_date")["variable_rate_pct"].astype(float).iloc[-1]) == 4.25
          and rt["effective_date"].max() <= "2026-12-31")
    ix = pd.read_csv(os.path.join(TARGET, reader.FILES["index"]), dtype=str)
    check("index: monthly from January 2006 to December 2026, a metropolitan and a regional series (SF13)",
          list(ix.columns) == ["month", "metro_dwelling_index", "regional_dwelling_index"]
          and ix["month"].iloc[0] == "2006-01" and ix["month"].iloc[-1] == "2026-12" and len(ix) == 252)
    dl = np.diff(np.log(ix[["metro_dwelling_index", "regional_dwelling_index"]].astype(float).values), axis=0)
    check("index: the two series are not one series shifted or scaled (R4)", abs(np.corrcoef(dl[:, 0], dl[:, 1])[0, 1])
          < 0.98 and not np.allclose(dl[1:, 0], dl[:-1, 1], atol=1e-4))
    car = reader.read_carried(TARGET)
    check("carried: the schedule's six amounts, the Build brief's as core.py files them (AUD %s million)"
          % ", ".join("%.3f" % core.BOOKED[b] for b in BOOKS),
          all(abs(car[b] * 1e6 - CARRIED[b]) < 0.5 and abs(car[b] - core.BOOKED[b]) < 5e-7 for b in BOOKS),
          {b: car[b] for b in BOOKS})
    wb = openpyxl.load_workbook(os.path.join(TARGET, reader.FILES["carried"]), data_only=True)
    nums = sorted({round(float(c.value), 2) for ws in wb.worksheets for row in ws.iter_rows() for c in row
                   if isinstance(c.value, (int, float)) and not isinstance(c.value, bool)})
    wb.close()
    allowed = sorted({round(CARRIED[b], 2) for b in BOOKS} | {round(sum(CARRIED.values()), 2)})
    check("carried: the schedule holds amounts only, no rate, loss or estimate (R4)", set(nums) <= set(allowed) | {2026},
          nums)
    return R


def documents(usable):
    import writeup
    pol = pdf_text("ecl_allowance_policy_home_lending.pdf")
    ter = pdf_text("home_loan_product_terms.pdf")
    col = pdf_text("collections_and_recoveries_standard.pdf")
    check("documents: each PDF extracts to text (positive control: its own title on the same extractor)",
          "Expected Credit Loss Allowance Policy: Home Lending" in pol and "Home Loan Product Terms" in ter
          and "Collections and Recoveries Standard: Home Lending" in col, (len(pol), len(ter), len(col)))
    PO, TE, CO = ("ecl_allowance_policy_home_lending.pdf", "home_loan_product_terms.pdf",
                  "collections_and_recoveries_standard.pdf")
    filed = [
        (pol, "SF1", "between 80 and 120 per cent of the amount carried"),
        (pol, "SF2", "twelve-month expected credit loss on the book's loans that are performing at the reporting date"),
        (pol, "SF3", "three instalments are unmet after any instalments held in advance have been applied"),
        (pol, "SF4", "share of the line's performing balance at the reporting date"),
        (pol, "SF5", "Exposure is the loan's scheduled balance at the reporting date"),
        (pol, "SF6", "plus default interest at the rate in the product terms from default to the sale"),
        (pol, "SF7", "held at their levels at the reporting date for the twelve months"),
        (pol, "SF8", "stays in the interest-only line for its whole life"),
        (pol, "SF10", "counts as a default under this policy even where its arrears are later cleared"),
        (pol, "SF6", "The sale proceeds are the price the security fetches at the mortgagee sale"),
        (pol, "SF6", "with the dwelling price indices held at their levels at the reporting date up to the sale"),
        (pol, "SF13", "dwelling price index for its region (metropolitan or regional)"),
        (pol, "SF6", "Loss given default is measured security by security"),
        (pol, "SF6", writeup.Q64A),
        (pol, "SF6", writeup.Q64B),
        (pol, "SF6", "and is nil on the share of defaults that are reinstated (6.2)"),
        (pol, "SF6", "The loss on a default is nil where the default is reinstated"),
        (pol, "SF15", "held by loans reaching default in the twelve months after the reporting date"),
        (ter, "SF12", "Payments in advance are held up to 24 instalments"),
        (ter, "default interest", "Default interest is charged at 8 per cent a year"),
        (ter, "the interest-only term", "The interest-only period runs for five years from settlement"),
        (ter, "the reversion", "repay the amount borrowed over 25 years at the standard variable rate then applying"),
        (col, "the arrangement", "the instalment due plus half an instalment each month"),
        (col, "SF11", "settled, or the residual written off, by the thirtieth month after default"),
    ]
    miss = [k for doc, k, s in filed if s not in doc]
    check("documents: every pinned clause is filed in its document (%d clauses)" % len(filed), not miss, miss)
    import pdfplumber
    import pypdf
    other = {}
    for f in (PO, TE, CO):
        path = os.path.join(TARGET, f)
        strict = " ".join(pg.extract_text() for pg in pypdf.PdfReader(path, strict=True).pages)
        with pdfplumber.open(path) as pdf:
            plumb = " ".join(pg.extract_text() or "" for pg in pdf.pages)
        other[f] = (re.sub(r"\s+", " ", strict), re.sub(r"\s+", " ", plumb))
    name_of = {id(pol): PO, id(ter): TE, id(col): CO}
    miss2 = [k for doc, k, s in filed if not all(s in x for x in other[name_of[id(doc)]])]
    check("documents: every pinned clause also read by a strict parser (pypdf, strict) and a second extractor "
          "(pdfplumber), so no reader a solver reaches for loses a clause (H25)", not miss2, miss2)
    never = r"hazard|surviv|simulat|cohort|roll rate|vintage|transition matri|probability of default|step-up|payment " \
            r"shock|maturity wall|stale|less reliable|default later|conversion wave|stage [123]|overlay|last year's model"
    hits = [(n, m.group(0)) for n, d in (("policy", pol), ("terms", ter), ("collections", col))
            for m in re.finditer(never, d, re.I)]
    check("documents: no method word and no sentence on a mechanism in any document (positive control above)",
          not hits, hits[:4])
    figs = [m.group(0) for d in (pol, ter, col) for m in re.finditer(r"\d+(\.\d+)? per cent", d)]
    check("documents: the only per cent figures filed are the tolerance and default interest (no rate, loss or "
          "estimate, R4)", set(figs) <= {"20 per cent", "80 per cent", "120 per cent", "8 per cent"}, sorted(set(figs)))
    # a document is issued on or after the approval or issue it records; terms may be published before they take effect
    dated = {"ecl_allowance_policy_home_lending.pdf": ("approved", "18 November 2026", "2026-11-18"),
             "collections_and_recoveries_standard.pdf": ("issued", "3 March 2025", "2025-03-03"),
             "home_loan_product_terms.pdf": ("effective", "1 July 2026", None)}
    lines = []
    for f, (what, said, d) in dated.items():
        info = subprocess.run(["pdfinfo", "-isodates", os.path.join(TARGET, f)], capture_output=True, text=True).stdout
        m = re.search(r"CreationDate:\s+(\S+)", info)
        saved = str(pd.Timestamp(m.group(1)).tz_convert("Australia/Melbourne").date()) if m else None
        lines.append((f, said in pdf_text(f), d, saved))
    check("documents: each records its own approval, issue or effective date, is saved on or after the approval or "
          "issue it records, and none is saved after the pull", all(
              ok and saved is not None and (d is None or d <= saved) and saved <= META["as_of"]
              for f, ok, d, saved in lines), lines)
    words = re.compile(rb"synthetic|simulated|fictional|golden|ground truth|answer key|rubric|placeholder|example\.com|"
                       rb"lorem|random_state|seed=|for this task|generated by", re.I)
    found = []
    for f in usable:
        p = os.path.join(TARGET, f)
        if f.endswith(".pdf"):
            txt = pdf_text(f).encode()
        elif f.endswith(".xlsx"):
            wb = openpyxl.load_workbook(p, read_only=True)
            txt = " ".join(str(c) for ws in wb.worksheets for row in ws.iter_rows(values_only=True) for c in row
                           if c is not None).encode()
            wb.close()
        elif f.endswith(".db"):
            c2 = sqlite3.connect("file:%s?mode=ro" % p, uri=True)
            txt = " ".join(str(x) for t in ("recovery_case", "posting_type") for row in c2.execute(
                "SELECT * FROM %s" % t) for x in row).encode()
            c2.close()
        else:
            txt = open(p, "rb").read()
        if len(txt) < 100:
            found.append((f, "empty extraction"))
        for m in words.finditer(txt):
            found.append((f, m.group(0)))
    check("pack: no build, grading or placeholder word in any file's text, every file extracted (non-empty)",
          not found, found[:4])
    asof = META["as_of"]
    late = []
    for f, cols in ((reader.FILES["ledger"], ("value_date", "posting_date")), (reader.FILES["rates"], ("effective_date",)),
                    (reader.FILES["register"], ("settlement_date", "closed_date"))):
        d = pd.read_csv(os.path.join(TARGET, f), dtype=str, keep_default_na=False, usecols=list(cols))
        for c in cols:
            v = d[c][d[c] != ""]
            if len(v) and v.max() > asof:
                late.append((f, c, v.max()))
    check("pack: no extract carries an event dated after the pull (interest-only expiry is a contract date)", not late,
          late)


# ------------------------------------------------------------------------------------------ the fork table, SF1..SF14
def forks(Wp, PP):
    g = {b: F["ratio"][NAME[b]] for b in BOOKS}
    lo = {b: F["battery"]["ratio_lo"][NAME[b]] for b in BOOKS}
    hi = {b: F["battery"]["ratio_hi"][NAME[b]] for b in BOOKS}
    same = all(call_of(x[b]) == call_of(x[b], 1 / 1.2, 1 / 0.8) for x in (g, lo, hi) for b in BOOKS)
    check("SF1 the tolerance read as the carried amount within 20 per cent of the estimate files the same call on the "
          "golden and on both ends of the %d crossed rebuilds" % F["battery"]["n"], same)
    check("SF2 the twelve-month measure on loans performing at the reporting date: the panel holds performing loans "
          "only and no loan settled after it", F["r1_panel"]["performing_loans"] == F["backup"]["counts"][
              "performing_loans"] and "Lending settled after the reporting date is outside this measure" in pdf_text(
              "ecl_allowance_policy_home_lending.pdf"))
    M = reader.patch(reader.estimators(), PP)
    SS = M.state_at(Wp, T)
    shown = int((SS["stopped"] & (SS["b"] >= 0)).sum())
    check("SF3 reading (b), three payments not received whatever is held in advance, is refuted on the tape: loans "
          "stopped at the balance date and shown under 30 days past due", shown == F["backup"]["state"][
              "stopped_shown_current"] and shown > 0, shown)
    ok4 = all(abs(l["ecl"] - round(l["balance"] * l["rate"] / 100 * l["lgd"] / 100, 2)) < 0.011 for l in F["lines"])
    check("SF4 the default rate on balance: every schedule line's loss is its balance times its rate times the book's "
          "loss given default", ok4)
    bal = {b: float(SS["bal"][SS["book"] == i].sum()) for i, b in enumerate(BOOKS)}
    check("SF5 exposure is the scheduled balance at the reporting date, advances not deducted: the lines' balances are "
          "the tape's", all(abs(bal[b] - BAL_PI[b] - BAL_IO[b]) < 1.0 for b in BOOKS))
    import writeup
    ob = F["off_basis"]
    ts = ob["two_stage"]
    est = NAME["est"]
    fam3_labels = {x["label"] for x in F["step3_family"]}
    aged = [x for x in ts if x["aged"]]
    check("SF6 the basis is filed (CR-POL-14 6.4, read through three extractors above) and quoted in step 3's first "
          "sub-step word for word", writeup.Q64A in SUB and writeup.Q64B in SUB
          and "(CR-POL-14, section 6.4)" in SUB.split("### Independent step 3")[1].split("\n2. ")[0])
    check("SF6 every rival the basis refuses is recomputed on the cut pack and filed as refused, none a member of step "
          "3's family: the twelve two-stage specifications (%d carrying valuation age, Eastlake legacy %.3f to %.3f, %d "
          "of them a release) and the loss tables (the loss record %.3f, each book's own rate %.3f, the age-banded table "
          "%.3f on Eastlake legacy)" % (len(aged), min(x["sev"][est] for x in aged), max(x["sev"][est] for x in aged),
                                         sum(x["call"][est] == "release" for x in aged), ob["tables"]["hurried"]["sev"][est],
                                         ob["tables"]["direct"]["sev"][est], ob["tables"]["shortcut"]["sev"][est]),
          [x["label"] for x in ts] == [lab for lab, _ in core.TWO_STAGE] and len(ts) == 12 and len(aged) == 10
          and all(len(x["sev"]) == 6 and len(x["letters"].split()) == 6 for x in ts)
          and not ({x["label"] for x in ts} & fam3_labels) and {"hurried", "shortcut", "direct"} <= set(ob["tables"])
          and all(not in_band("sev", "est", ob["tables"][k]["sev"][est]) for k in ("hurried", "shortcut", "direct"))
          and F["battery"]["n"] == len(F["step1_family"]) * len(F["step2_family"]) * len(F["step3_family"]))
    check("SF6 the basis decides: off it the call moves on Eastlake legacy (the loss record and the age-banded table a "
          "release, each book's own rate a top up, %d of the %d aged two-stage specifications a release)" % (
              sum(x["call"][est] == "release" for x in aged), len(aged)),
          ob["tables"]["hurried"]["call"][est] == "release" and ob["tables"]["shortcut"]["call"][est] == "release"
          and ob["tables"]["direct"]["call"][est] == "top up" and any(x["call"][est] != F["call"][est] for x in aged))
    check("SF6 the box states the refused family and says the sales do not rule between it and the basis",
          "%.3f to %.3f" % (ob["aged"]["sev"][est][0], ob["aged"]["sev"][est][1]) in SUB
          and "The settled sales alone do not rule between that model and section 6.4's basis" in SUB
          and "The policy rules between them." in SUB)
    pn = F["backup"]["pinned_no_gain"]
    q71 = "repayment instruction are held at their levels at the reporting date for the twelve months"
    check("SF7 the 2027 scenario is the policy's 7.1, quoted in the blocks: every repayment instruction held where it "
          "stands; reset to the instalment due instead (no reading of the clause) Variable owner-occupier reads %.3f "
          "of carried and every other book's call is the golden's" % pn["voo_ratio"],
          pn["others_same"] and q71 in SUB and q71 in pdf_text("ecl_allowance_policy_home_lending.pdf"))
    check("SF8 the interest-only line holds loans written interest-only, converted or not: %d converted in the last "
          "quarter stay on it" % F["backup"]["state"]["io_converted_oct_dec_2026"],
          F["backup"]["state"]["io_converted_oct_dec_2026"] > 0
          and sum(F["backup"]["counts"]["by_book"][b]["io_loans"] for b in BOOKS) == F["backup"]["state"]["io_loans"])
    R = reader.read_register(TARGET)
    metro, regional = np.isin(R.book, [0, 1, 2, 3]), np.isin(R.book, [4, 5])
    check("blocks: step 3's two sentences group the books by security as the register holds it (every First-home, "
          "Variable owner-occupier, Construction and land and Investor security metropolitan, every Rural and "
          "lifestyle and Eastlake legacy security regional)",
          (R.pcl[metro] != 2).all() and (R.pcl[regional] == 2).all()
          and "a. The four books secured on metropolitan property:" in SUB
          and "b. The two books secured on regional property:" in SUB)
    check("SF9 one book code per loan on the register (the tape agrees on every row, asserted above), Eastlake's "
          "former identifiers mapping each to one register loan", R.n == F["backup"]["counts"]["register_loans"]
          and set(np.unique(R.book).tolist()) == set(range(6)) and len(R.former) == int((R.book == 5).sum()))
    check("SF10 a cured default is a default at nil loss: the cure share is fitted on resolved cases and the policy "
          "counts it", F["backup"]["severity_fit"]["cure"] == F["backup"]["resolved"]["cure_share"])
    check("SF11 sale outcomes measured on cohorts whose exits are all on file: every open case is younger than 30 "
          "months (asserted above) and the resolved set excludes them", F["backup"]["resolved"]["cases"]
          + F["backup"]["counts"]["open_cases"] <= F["backup"]["counts"]["cases"])
    cc = {x["label"]: x["values"] for x in F["step3_family"]}.get(results.LAB3_CLOSED)
    check("SF11 same call: the share reinstated on every case closed by the balance date (%.3f, against %.3f on the "
          "cases defaulted by June 2024) is step 3's fifteenth rebuild, every figure inside its band, crossed in the "
          "battery" % (F["off_basis"]["cure_closed"], F["off_basis"]["cure_resolved"]),
          cc is not None and all(in_band("sev", b, cc[NAME[b]]) for b in BOOKS) and len(F["step3_family"]) == 16
          and F["battery"]["same_call"])
    md = {x["label"]: x["values"] for x in F["step3_family"]}.get(results.LAB3_MID)
    s3 = SUB.split("### Independent step 3")[1].split("###")[0]
    check("SF22 the sale clock as the blocks state it: each 2027 default dated at the balance date, the stray read at "
          "today's age plus the months to the sale; dated at the middle of 2027 instead (every valuation half a year "
          "older) is step 3's sixteenth rebuild, every figure inside its band (Rural and lifestyle %.3f, Variable "
          "owner-occupier %.3f), crossed in the battery" % (md[NAME["rur"]], md[NAME["voo"]]),
          md is not None and F["step3_family"][-1]["label"] == results.LAB3_MID
          and all(in_band("sev", b, md[NAME[b]]) for b in BOOKS) and F["battery"]["same_call"]
          and "a default dated at the balance date" in s3 and "today's age plus the months to the sale" in s3
          and "dated at the middle of the year instead" in s3)
    mc = F["backup"]["mean_centred"]
    mc_out = [b for b in BOOKS if not in_band("sev", b, mc["sev"][b])]
    check("SF23 a lognormal whose mean, not its median, is the class's arithmetic sale ratio at every valuation age "
          "needs the log sale ratio to fall half the stray a year (%s); on the sales it rises in every class (%s a "
          "year, %s standard errors off), and that form files %s outside their bands with the same call, as step 3 "
          "states" % (", ".join("%.4f" % x for x in mc["fall_needed"]), ", ".join("%.4f" % x for x in mc["slope"]),
                      ", ".join("%.1f" % x for x in mc["z"]), ", ".join("%s %.3f" % (b, mc["sev"][b]) for b in mc_out)),
          all(x > 0 for x in mc["slope"]) and all(z > 2 for z in mc["z"]) and mc["same_call"] and mc_out
          and all(("%.4f" % x) in s3 for x in mc["slope"] + mc["fall_needed"]))
    ah = F["backup"]["advance_holders"]
    box = SUB.split("## Alternative Answers")[1]
    check("SF25 the cohort route with a band for instalments held in advance tops up Variable owner-occupier (%.1f per "
          "cent of carried) and the record refuses it: in the December 2021 to 2025 cohorts every principal-and-interest "
          "loan holding an advance was a standing over-payer (%d to %d a year, none other), while %d of today's %d are "
          "not; stated in the box" % (F["derived"]["refused_pct"]["advance_band_voo"], ah["cohort_ahead_lo"],
                                      ah["cohort_ahead_hi"], ah["today_not_standing"], ah["today_ahead"]),
          ah["cohort_not_standing"] == 0 and 0 < ah["today_not_standing"] < ah["today_ahead"]
          and F["derived"]["refused_pct"]["advance_band_voo"] > 120.0
          and F["stump_routes"]["S1"]["shortcut"]["answer"][0] == "Variable owner-occupier: top up"
          and "a band for instalments held in advance" in box)
    tc = F["backup"]["table_cuts"]
    lst = lambda xs: writeup.listing(["%g" % x for x in xs])
    check("SF26 the refused realised-loss routes and the sales tables recompute from the cuts the blocks name "
          "(loan-to-value at default cut at %s, valuation age at default at %s years, %d cases a cell; the sales "
          "tables at %s, %d sales a cell); results.py rebuilds the loss tables from these cuts and holds them to "
          "core.py's" % (lst(tc["lvr_cuts"]), lst(tc["age_cuts"]), tc["min_cases"],
                         "; ".join(lst(e) for e in tc["sales_cuts"]), tc["min_sales"]),
          tc["lvr_cuts"] == [float(x) for x in core.LVR_EDGES[1:-1]]
          and tc["age_cuts"] == [float(x) for x in core.AGE_EDGES[1:-1]]
          and "cut at %s, a band of fewer than %d cases" % (lst(tc["lvr_cuts"]), tc["min_cases"]) in s3
          and "also cut at %s years (a cell of fewer than %d cases" % (lst(tc["age_cuts"]), tc["min_cases"]) in box
          and all(("at %s" % lst(e)) in s3 for e in tc["sales_cuts"])
          and "each cell of %d sales or more" % tc["min_sales"] in s3
          and "the %s cases closed by 31 December 2026" % "{:,}".format(tc["closed_cases"]) in box)
    check("SF12 instalments in advance read as the system's count (asserted above) and capped at 24 in the rule",
          reader.CAP == 24.0)
    ix = pd.read_csv(os.path.join(TARGET, reader.FILES["index"]))
    rel = ix["metro_dwelling_index"] / ix["regional_dwelling_index"]
    regional = [reader.BOOK_CODE[i] for i in range(6) if ((R.book == i) & (R.pcl == 2)).any()]
    check("SF13 each security indexed on its region's series: every security carries a class, regional dwellings "
          "secure the %s books, and the two series part by %.0f per cent over the index's span, so the policy's region "
          "clause (filed, above) settles a choice that matters" % (" and ".join(regional), 100 * (rel.max() / rel.min()
                                                                                                   - 1)),
          set(R.pcl.tolist()) == {0, 1, 2} and regional == ["RLS", "EBL"] and rel.max() / rel.min() > 1.05)
    fam1 = {x["label"]: x["values"] for x in F["step1_family"]}
    fam2 = {x["label"]: x["values"] for x in F["step2_family"]}
    s1 = [v for k, v in fam1.items() if "seed" in k]
    s2 = [v for k, v in fam2.items() if "seed" in k]
    check("SF14 another seed (%d) moves no figure out of its band and files the same call" % F["seeds"]["alternate"],
          len(s1) == 1 and len(s2) == 1 and all(in_band("pd_pi", b, s1[0][NAME[b]]) for b in BOOKS)
          and all(in_band("pd_io", b, s2[0][NAME[b]]) for b in IO_BOOKS) and F["battery"]["same_call"])
    return SS


# ------------------------------------------------------------------------------------------------- the bar block
def golden_with(items):
    reader.MISHANDLE = frozenset(items)
    try:
        Wf, Wp, P, info = reader.build(TARGET)
    finally:
        reader.MISHANDLE = frozenset()
    M = reader.patch(reader.estimators(), P)
    SS = M.state_at(Wp, M.T)
    S1 = M.sub(SS, np.isin(SS["typ"], M.PI))
    S2 = M.sub(SS, SS["typ"] == 2)
    S3 = M.sev_state(Wp)
    P0 = M.fit_hazards(Wf)
    g1 = M.by_book(S1, M.project(S1, P0, R=F["seeds"]["replications_step1"]), M.PI)
    g2 = M.by_book(S2, M.project(S2, P0, R=F["seeds"]["replications_step2"]), M.IO)
    g3 = M.sev_by_book(S3, M.severity(S3, M.fit_severity(Wp)))
    return g1, g2, g3


def lost_results(name):
    """the results a pass files outside their bands (a figure result) or wrong (the call)"""
    out = []
    for r in E["results"]:
        g, p = r["golden"], r["passes"][name]
        if isinstance(g, list):
            if p != g:
                out.append(r["id"])
        elif any(k in p and not (r["bands"][k][0] <= p[k] <= r["bands"][k][1]) for k in r["bands"]):
            out.append(r["id"])
    return out


def bar(usable):
    # R1 ------------------------------------------------------------------------------------------------------
    heads = []
    for f in usable:
        p = os.path.join(TARGET, f)
        if f.endswith(".csv"):
            heads += [(f, c) for c in open(p, encoding="utf-8").readline().strip().split(",")]
        elif f.endswith(".xlsx"):                           # a header row: three or more labels side by side
            wb = openpyxl.load_workbook(p, read_only=True)
            for ws in wb.worksheets:
                for row in ws.iter_rows(values_only=True, max_row=12):
                    labels = [c for c in row if isinstance(c, str)]
                    if len(labels) >= 3:
                        heads += [(f, c) for c in labels]
            wb.close()
        elif f.endswith(".db"):
            c2 = sqlite3.connect("file:%s?mode=ro" % p, uri=True)
            heads += [(f, r[1]) for t in ("recovery_case", "case_posting", "posting_type")
                      for r in c2.execute("PRAGMA table_info(%s)" % t)]
            c2.close()
    res = re.compile(r"\bpd\b|probab|default_rate|default rate|lgd|loss_given|loss given|loss_rate|ecl\b|expected "
                     r"credit|stage|cure|roll|transition|score|flag|months_since|stopped|step_up|step-up|shock|indexed|"
                     r"\blvr\b|\bltv\b|valuation_age|maturity|remaining", re.I)
    hits = [h for h in heads if res.search(h[1])]
    check("R1 the field's raw material ships at its grain (loan-months, transactions, valuation events, case "
          "postings) and no shipped column or header holds a result", not hits, hits[:5])
    # R2 ------------------------------------------------------------------------------------------------------
    gold = (F["pd_pi"], F["pd_io"], F["sev"])
    for item, what in (("repeats_earlier", "the earlier of a loan-month's two tape rows kept"),
                       ("former_dropped", "the Eastlake rows keyed by building-society numbers dropped"),
                       ("reversals_kept", "reversed postings left live"),
                       ("represented_missed", "dishonours re-presented and cleared counted as missed"),
                       ("valuation_repeats_kept", "same-day repeat valuations kept twice"),
                       ("late_costs_dropped", "the final costs invoice after a sale left out")):
        t0 = time.time()
        g1, g2, g3 = golden_with([item])
        out = ["%s_%s %.3f" % (pre, b, v) for pre, g in (("pd_pi", g1), ("pd_io", g2), ("sev", g3))
               for b, v in g.items() if not in_band(pre, b, v)]
        moved = max(abs(v / gold[i][NAME[b]] - 1) for i, g in enumerate((g1, g2, g3)) for b, v in g.items())
        lt, _ = ecl_letters(g1, g2, g3)
        check("R2 %s: every graded figure stays inside its band and the call holds (largest move %.1f per cent, "
              "%.0f s)" % (what, 100 * moved, time.time() - t0), not out and lt == GOLD_LETTERS, out or lt)
    # R3 ------------------------------------------------------------------------------------------------------
    res_ = {r["id"]: r for r in E["results"]}
    rows = []
    for rid, pre in (("R2", "pd_pi"), ("R3", "pd_io"), ("R4", "sev")):
        r = res_[rid]
        for b in PRE[pre]:
            v = r["passes"]["careful"][NAME[b]]
            lo, hi = F[pre + "_band"][NAME[b]]
            gap = max(lo - v, v - hi) / F[pre][NAME[b]]
            rows.append((pre, b, v, gap))
    lost = [x for x in rows if x[3] > 0]
    near = [x for x in lost if x[3] < 0.01]
    # the rubric grades each step's figures in sentences (figures.json <pre>_sentence); a criterion the pass loses must
    # be lost by a figure 3 per cent or more outside its band, so a figure it files under 1 per cent outside never
    # decides a criterion
    crit = {}
    for pre, b, v, gap in rows:
        crit.setdefault((pre, F[pre + "_sentence"][NAME[b]]), []).append(gap)
    lost_c = {k: max(g) for k, g in crit.items() if max(g) > 0}
    loose = [x for x in near if lost_c[(x[0], F[x[0] + "_sentence"][NAME[x[1]]])] < 0.03]
    check("R3 the careful but hurried pass loses each graded sentence it loses by a figure 3 per cent or more outside "
          "its band (%d of %d sentences lost, the nearest by %.1f per cent; the rest inside), and each figure it files "
          "under 1 per cent outside sits in such a sentence (%s)" % (
              len(lost_c), len(crit), 100 * min(lost_c.values()),
              ", ".join("%s_%s %.1f per cent" % (p, b, 100 * g) for p, b, v, g in near) or "none"),
          all(g >= 0.03 for g in lost_c.values()) and not loose,
          ["%s_%s %.3f %.1f%%" % (p, b, v, 100 * g) for p, b, v, g in loose])
    hard_pre = ("pd_pi", "pd_io")                         # steps 1 and 2; step 3 is made on the policy's basis
    wide = {pre: sum(1 for x in lost if x[0] == pre and x[3] >= 0.03) for pre in PRE}
    check("R3 on each hard step (1 and 2) most of the figures the pass loses miss their band by 3 per cent or more",
          all(wide[pre] * 2 >= sum(1 for x in lost if x[0] == pre) for pre in hard_pre), wide)
    check("R3 the careful but hurried pass misses each hard step: steps 1 and 2 each lose most of their figures (and "
          "step 3, read off the loss record, loses %d of 6)" % sum(1 for x in lost if x[0] == "sev"),
          all(sum(1 for x in lost if x[0] == pre) >= len(PRE[pre]) / 2 for pre in hard_pre))
    check("R3 the careful but hurried pass files the wrong call", res_["R6"]["passes"]["careful"] != res_["R6"]["golden"])
    # R4 ------------------------------------------------------------------------------------------------------
    tp = pd.read_csv(os.path.join(TARGET, reader.FILES["tape"]), usecols=["loan_id", "month_end", "sched_balance"],
                     dtype=str)
    tp["t"] = reader.t_of_any(tp["month_end"].values)
    sums = tp.assign(b=tp["sched_balance"].astype(float)).groupby("t")["b"].agg(["sum", "count"])
    dupm = int(sums.duplicated().sum())
    check("R4 no copied or backfilled block: no two month ends on the tape carry the same balance total and count",
          dupm == 0, dupm)
    del tp
    # R5 ------------------------------------------------------------------------------------------------------
    st = F["backup"]["state"]
    fp1 = F["backup"]["fitted"]["counts"]["stops_quiet_by_book"]
    check("R5 S1's factor across the data: stops on every book and instalments in advance held by %.0f per cent of "
          "standard variable borrowers, not on the deciding book alone" % (100 * st["advance_share_1plus"]),
          min(fp1) > 100 and st["advance_share_1plus"] > 0.5)
    conv = [r for r in F["backup"]["conversions_2027"]]
    books27 = {r["book"] for r in conv}
    check("R5 S2's factor across the data: 2027 conversions on all four interest-only books, and conversions in every "
          "year on the tape (%s)" % ", ".join("%d in %d" % (r["loans"], r["year"]) for r in F["backup"][
              "conversions_by_year"]), books27 == set(IO_BOOKS) and all(r["loans"] >= 200 for r in F["backup"][
              "conversions_by_year"]), sorted(books27))
    age = st["valuation_age"]
    check("R5 step 3's valuation ages across the data: valuations aged from %.1f to %.1f years across the six books and repeat "
          "valuations in every class" % (min(age.values()), max(age.values())), min(age.values()) > 1.0
          and min(r["pairs"] for r in F["backup"]["stray_by_gap"]) > 100)
    gl = GOLD_LETTERS.split()
    for s, opened, who in (("S1", "voo", "S1"), ("S2", "inv", "S2"), ("S3", "est", "step 3 read off the loss record")):
        lt = F["lattice"][s]["letters"].split()
        flips = [BOOKS[i] for i in range(6) if lt[i] != gl[i]]
        check("R5 %s misread alone moves figures on several books and flips the call on %s only (the misreading "
              "decides nothing elsewhere)" % (who, NAME[opened]), flips == [opened], flips)
    lost_r = lost_results("careful")
    for j in [x for x in E["factorial"]["judgments"] if x.get("kind") == "stump"]:
        resc = j["alone"]["results_rescued"]
        check("R5 %s alone corrected on the hurried pass rescues %d of the %d results that pass loses (a third or "
              "fewer)" % (j["id"], len(resc), len(lost_r)), len(resc) <= len(lost_r) / 3.0 and set(resc) <= set(
                  lost_r), resc)
    # R6 ------------------------------------------------------------------------------------------------------
    hur = {k: F["step%d_routes" % k]["hurried"] for k in (1, 2, 3)}
    gol = {1: F["pd_pi"], 2: F["pd_io"], 3: F["sev"]}
    literal = {0: (2, None), 1: (1, "shortcut"), 2: (3, "shortcut")}   # each hint as a hurried run would execute it
    for i, h in enumerate(E["hints"]):
        step, route = literal[i]
        use = dict(hur)
        use[step] = gol[step] if route is None else F["step%d_routes" % step][route]
        got = []
        for rid, k, pre in (("R2", 1, "pd_pi"), ("R3", 2, "pd_io"), ("R4", 3, "sev")):
            if all(in_band(pre, b, use[k][NAME[b]]) for b in PRE[pre]) and not all(
                    in_band(pre, b, hur[k][NAME[b]]) for b in PRE[pre]):
                got.append(rid)
        lt, _ = ecl_letters(use[1], use[2], use[3])
        if lt == GOLD_LETTERS:
            got.append("R6")
        check("R6 hint %d executed literally on the hurried pass rescues %s and no others" % (i + 1, h["rescues"] or
                                                                                              "nothing"),
              sorted(got) == sorted(h["rescues"]), got)
    # R7 ------------------------------------------------------------------------------------------------------
    offs = []
    for k, pre in ((1, "pd_pi"), (2, "pd_io"), (3, "sev")):
        for m in F["step%d_family" % k]:
            for b in PRE[pre]:
                if not in_band(pre, b, m["values"][NAME[b]]):
                    offs.append("%s %s_%s %.3f" % (m["label"], pre, b, m["values"][NAME[b]]))
    check("R7 every golden-family rebuild lands inside each figure's band (%d rebuilds)" % sum(
        len(F["step%d_family" % k]) for k in (1, 2, 3)), not offs, offs[:4])
    check("R7 all %d crossed rebuilds file the golden call (%d by %d by %d)" % (
        F["battery"]["n"], len(F["step1_family"]), len(F["step2_family"]), len(F["step3_family"])),
          F["battery"]["same_call"] and F["battery"]["n"] == 3648 == len(F["step1_family"]) * len(F["step2_family"])
          * len(F["step3_family"]))
    est_ = NAME["est"]
    check("R7 Eastlake legacy's loss-given-default band excludes one sale spread per class (%.3f) and the loss record "
          "by region and loan-to-value band (%.3f), and the audit's 2.057 and 1.737" % (
              F["step3_routes"]["rigorous"][est_], F["step3_routes"]["hurried"][est_]),
          not any(in_band("sev", "est", v) for v in (F["step3_routes"]["rigorous"][est_],
                                                     F["step3_routes"]["hurried"][est_], 2.057, 1.737)))
    B = F["backup"]
    rg = B["refused_one_resume"]["groups"]
    r1, r7 = rg[0]["resumed"] / rg[0]["stopped"], rg[-1]["resumed"] / rg[-1]["stopped"]
    se = np.sqrt(r1 * (1 - r1) / rg[0]["stopped"] + r7 * (1 - r7) / rg[-1]["stopped"])
    check("R7 one resume rate whatever the months stopped is refused by the resume share falling from %.3f after one "
          "month to %.3f after seven or more (%.1f standard errors)" % (r1, r7, (r1 - r7) / se), (r1 - r7) / se > 2)
    cb = B["conv_by_stepup"]
    rate = [o / e for o, e in zip(cb["stops"], cb["expected_paying"])]
    fa_, fl_, fo_ = cb["forms"]["as_filed"], cb["forms"]["loglin"], cb["forms"]["one_effect"]
    check("R7 one conversion effect whatever the step-up is refused: first-year stops over the paying rate's "
          "expectation rise with the step-up (%s); the fit as filed misses by %.1f standard errors at most, one effect "
          "by %.1f, the log-linear form by %.1f" % (", ".join("%.1f" % x for x in rate), fa_["worst_se"],
                                                   fo_["worst_se"], fl_["worst_se"]),
          all(x < y for x, y in zip(rate, rate[1:])) and fa_["worst_se"] <= 3.0 and fo_["worst_se"] > 3.0
          and fl_["worst_se"] > 3.0)
    sv = B["severity_fit"]
    sr, s2 = sv["sale_ratio"], sv["sale_ratio_2se"]
    check("R7 one sale ratio for every class is refused: regional sales clear at %.3f against %.3f and %.3f "
          "metropolitan, beyond two standard errors" % (sr[2], sr[0], sr[1]), sr[2] + s2[2] < min(sr[0] - s2[0],
                                                                                                    sr[1] - s2[1]))
    sg = B["stray_by_gap"]
    check("R7 one sale spread whatever the valuation's age is refused: repeat valuations stray more the further apart "
          "(%s)" % ", ".join("%.3f" % r["mean_sq"] for r in sg), all(sg[i]["mean_sq"] < sg[i + 1]["mean_sq"]
                                                                     for i in range(len(sg) - 1)))
    vs, vse = sv["stray_var_per_year"], sv["stray_var_se"]
    check("R7 one stray rate for every class is refused: the regional class strays faster beyond two standard errors",
          vs[2] - 2 * vse[2] > max(vs[0] + 2 * vse[0], vs[1] + 2 * vse[1]))
    fm = F["first_miss"]
    check("R7 the first-miss check rules between step 1's routes: the golden predicts %.1f of %d against %d observed, "
          "the roll rate %.1f, the cut-off %.1f" % (fm["golden"], fm["n"], fm["truth"], fm["roll"], fm["cutoff"]),
          abs(fm["golden"] - fm["truth"]) < 2 * np.sqrt(fm["truth"]) and abs(fm["roll"] - fm["truth"]) > 4 * np.sqrt(
              fm["truth"]) and abs(fm["cutoff"] - fm["truth"]) > 4 * np.sqrt(fm["truth"]))
    # the rivals the determinism judge raised, each with its figure and the check or clause that rules on it
    op = B["over_payers"]
    cut = {r["kind"]: r for r in op["after_cut"]}
    c_, s_ = cut["cut_only"], cut["standing"]
    ev = B["refused_every_over"]
    mv = [NAME[b] for b in BOOKS if ev["call"][b] != F["call"][NAME[b]]]
    check("R7 SF16 the over-payer multiplier on every instruction above the instalment (%d of %d standard variable loans, "
          "against %d standing over-payers) moves %s and is refused by the stops after the July 2026 cut: %d among "
          "borrowers over-paying only because of it against %.1f at the base rate and %.1f under the multiplier, %d "
          "among standing over-payers against %.1f under it" % (
              op["instruction_above"], op["variable_loans"], op["standing"], ", ".join(mv), c_["stops"],
              c_["expected_base"], c_["expected_multiplier"], s_["stops"], s_["expected_multiplier"]),
          mv == ["Variable owner-occupier"] and not ev["same_call"]
          and abs(c_["stops"] - c_["expected_base"]) < 2 * np.sqrt(c_["expected_base"])
          and c_["expected_multiplier"] - c_["stops"] > 4 * np.sqrt(c_["expected_multiplier"])
          and abs(s_["stops"] - s_["expected_multiplier"]) < 2 * np.sqrt(s_["expected_multiplier"]))
    hz = B["hazard_io"]
    lo_, hi_ = hz["check"][0], hz["check"][1]
    n_ = lo_["defaults"] + hi_["defaults"]
    p_ = lo_["one_effect_expects"] / (lo_["one_effect_expects"] + hi_["one_effect_expects"])
    z_ = (lo_["defaults"] - n_ * p_) / np.sqrt(n_ * p_ * (1 - p_))
    ra = B["refused_one_hazard"]["rate"]
    out_a = [b for b in ("fhb", "inv", "rur") if not in_band("pd_io", b, ra[b])]
    fade = [b for f in ("B", "C", "D") for b in IO_BOOKS if not in_band("pd_io", b, hz["rate"][f][b])]
    check("R7 one default-hazard effect for every month since conversion is refused: in months 24 to 59 after it %d "
          "defaults at step-ups to %.2f against %.1f expected and %d at %.2f and over against %.1f (%.1f standard "
          "errors); it files %s outside their bands, while the three forms that let the effect fade sit inside" % (
              lo_["defaults"], lo_["stepup_to"], lo_["one_effect_expects"], hi_["defaults"], hi_["stepup_from"],
              hi_["one_effect_expects"], z_, ", ".join(NAME[b] for b in out_a)),
          z_ > 2.5 and len(out_a) == 3 and not fade, fade)
    npo = B["refused_no_payouts"]["rate"]
    check("R7 SF15 the default hazards followed with the payouts left out are refused by CR-POL-14 5.2 (loans reaching "
          "default, filed above): Construction and land %s, outside its band under every form" % ", ".join(
              "%.3f" % npo[f]["con"] for f in ("A", "B", "C", "D")),
          all(not in_band("pd_io", "con", npo[f]["con"]) for f in ("A", "B", "C", "D")))
    sc = B["sale_clock"]
    mx = B["refused_clock_mixed"]["sev"]
    out_m = [NAME[b] for b in BOOKS if not in_band("sev", b, mx[b])]
    check("R7 SF17 the stray read at the balance date's age with the sale noise fitted at the sale is refused: it expects a "
          "mean squared sale residual of %.4f against %.4f observed, which the stray read at the sale reproduces, and "
          "files %d of six losses given default outside their bands" % (sc["mean_sq_mixed"], sc["mean_sq_observed"],
                                                                         len(out_m)),
          abs(sc["mean_sq_at_sale"] - sc["mean_sq_observed"]) < 1e-6 and sc["mean_sq_mixed"] < 0.95 * sc[
              "mean_sq_observed"] and len(out_m) >= 3, out_m)
    rm = B["ratio_month"]
    rd = B["refused_ratio_default"]["sev"]
    out_r = [NAME[b] for b in BOOKS if not in_band("sev", b, rd[b])]
    check("R7 SF18 the sale ratio read against the valuation indexed to the default month is refused by CR-POL-14 6.3 "
          "(indices held at their reporting-date levels up to the sale, filed above): its ratios run %.1f to %.1f per "
          "cent above the sale month's, the index's mean move over a workout, and it files %d of six losses given "
          "default outside their bands" % (100 * min(d / a - 1 for d, a in zip(rm["ratio_default"], rm["ratio_sale"])),
                                           100 * max(d / a - 1 for d, a in zip(rm["ratio_default"], rm["ratio_sale"])),
                                           len(out_r)),
          all(d > a for d, a in zip(rm["ratio_default"], rm["ratio_sale"])) and len(out_r) >= 3, out_r)
    dc = B["refused_day_count"]
    out_d = [NAME[b] for b in BOOKS if not in_band("sev", b, dc["sev"][b])]
    check("R7 SF20 the sale clock is calendar months from the default month to the month the case closed on its sale: "
          "the default-interest postings run one a calendar month over exactly those months on %d of %d sales, each "
          "8 per cent a year of the balance at default; a day count to the sale proceeds' posting (mean %.2f months "
          "against %.2f) books less interest than they show, and files %d of six losses given default outside their "
          "bands%s" % (sc["din_match"], sc["sales"], sc["day_count_mean_early"], sc["calendar_mean_early"],
                       len(out_d), "" if dc["same_call"] else ", and moves the call"),
          sc["din_match"] == sc["sales"] and sc["din_rate_max_dev"] < 1e-4
          and sc["day_count_mean_early"] < sc["calendar_mean_early"], out_d)
    fam3 = {f["label"]: f["values"] for f in F["step3_family"]}
    alt = [lab for lab in fam3 if lab.startswith(("the spread read from the sales themselves",
                                                   "the stray read at the balance date's age"))]
    off = [(lab, NAME[b]) for lab in alt for b in BOOKS if not in_band("sev", b, fam3[lab][NAME[b]])]
    tables = [lab for lab in alt if "a table by" in lab]
    check("R7 SF17 SF19 the stray read at today's age with the sale noise refitted at default, and the spread read from "
          "the sales themselves (a line by class, one intercept, tables by class at %d cuts of the years since "
          "valuation), sit inside every loss-given-default band (%d rebuilds), so each files the golden call" % (
              len(tables), len(alt)), len(alt) == 3 + len(tables) and len(tables) >= 1 and not off, off)
    inside = []
    for k, pre in ((1, "pd_pi"), (2, "pd_io"), (3, "sev")):
        for rn, vals in F["step%d_routes" % k].items():
            inside += [(k, rn, b) for b in PRE[pre] if in_band(pre, b, vals[NAME[b]])]
    deciding = [x for x in inside if (x[0], x[2]) in {(1, "voo"), (2, "inv"), (3, "est")}]
    check("R7 no wrong route earns the figure its step decides (Variable owner-occupier's principal-and-interest rate, "
          "Investor's interest-only rate, Eastlake legacy's loss given default), and the widened bands take in no route "
          "figure: %d route figures inside a band, the 20 on file, none on a deciding figure" % len(inside),
          not deciding and len(inside) <= 20,
          deciding or inside)


# ------------------------------------------------------------------------------- bands, margins and the factorial
def figures():
    for pre in PRE:
        for b in PRE[pre]:
            g = F[pre][NAME[b]]
            lo, hi = F[pre + "_band"][NAME[b]]
            check("band: %s_%s %.3f inside %.3f to %.3f, 3 per cent or more each side" % (pre, b, g, lo, hi),
                  lo <= 0.97 * g + 0.0011 and hi >= 1.03 * g - 0.0011 and lo < g < hi)
    core_b = {}
    for m in re.finditer(r"^\| (pd_pi|pd_io|sev)_(\w+) \| step\d \| ([\d.]+) \| ([\d.]+) to ([\d.]+) \|", NOTE, re.M):
        core_b[(m.group(1), m.group(2))] = (float(m.group(4)), float(m.group(5)))
    out = ["%s_%s %.3f" % (pre, b, F[pre][NAME[b]]) for pre in PRE for b in PRE[pre]
           if not core_b[(pre, b)][0] <= F[pre][NAME[b]] <= core_b[(pre, b)][1]]
    check("core: every pack figure inside the band core.py printed on the world (%d figures)" % len(core_b),
          len(core_b) == 16 and not out, out)
    m = re.search(r"^\| golden \|[^\n]*\| ([htr] [htr] [htr] [htr] [htr] [htr]) \|$", NOTE, re.M)
    check("core: the pack's call is core.py's (%s)" % GOLD_LETTERS, m is not None and m.group(1) == GOLD_LETTERS)
    lt, ratio = ecl_letters(F["pd_pi"], F["pd_io"], F["sev"])
    check("call: the six calls recompute from the sixteen figures and the schedule lines' balances", lt == GOLD_LETTERS
          and all(abs(ratio[b] - F["ratio"][NAME[b]]) < 0.0011 for b in BOOKS))
    dist = {b: min(abs(F["ratio"][NAME[b]] - 0.8), abs(F["ratio"][NAME[b]] - 1.2)) for b in BOOKS}
    check("call: every book 10 points or more from its nearest line (nearest %s at %.1f)" % (
        min(dist, key=dist.get), 100 * min(dist.values())), min(dist.values()) >= 0.10)
    side = all(call_of(F["battery"]["ratio_lo"][NAME[b]]) == call_of(F["battery"]["ratio_hi"][NAME[b]])
               == call_of(F["ratio"][NAME[b]]) for b in BOOKS)
    check("call: both ends of the battery on the golden's side of every line", side)
    two = [r for r in F["forcing"]["rows"] if "20 per cent" not in r["input"]]
    check("forcing: every fitted input moved by two standard errors either way files the golden call (%d moves)" %
          len(two), len(two) >= 12 and all(r["same"] for r in two) and F["forcing"]["two_se_all_same"])
    lat = {k: v["letters"] for k, v in F["lattice"].items()}
    check("factorial: each stump lost alone moves the call (S1, S2), and so does step 3 read off the loss record",
          all(lat[s] != GOLD_LETTERS for s in ("S1", "S2", "S3")), lat)
    check("factorial: no stump fixed alone reaches the call, with step 3 made on the basis or read off the record",
          all(lat[k] != GOLD_LETTERS for k in ("S1", "S2", "S2+S3", "S1+S3", "S1+S2", "S1+S2+S3")))
    stumps = sorted(j["id"] for j in E["factorial"]["judgments"] if j.get("kind") == "stump")
    check("factorial: two stumps (level 4), steps 1 and 2 hard at 27.5 points each, step 3 at 20 on the policy's basis",
          stumps == ["S1", "S2"] and E["steps"]["1"]["hard"] and E["steps"]["2"]["hard"] and not E["steps"]["3"]["hard"]
          and [E["steps"][k]["share"] for k in ("1", "2", "3")] == [27.5, 27.5, 20], (stumps, E["steps"]))
    wb_ = {k: v["letters"] for k, v in F["whole_routes_basis"].items()}
    check("routes: every whole route with step 3 made on the basis files a wrong call (%d routes)" % len(wb_),
          all(v != GOLD_LETTERS for v in wb_.values()), wb_)
    wr = {k: v["letters"] for k, v in F["whole_routes"].items()}
    check("routes: every whole route files a wrong call (%d routes)" % len(wr), all(v != GOLD_LETTERS for v in
                                                                                       wr.values()), wr)
    for s, who in (("S1", "S1"), ("S2", "S2"), ("S3", "step 3 off the basis")):
        sh = F["stump_routes"][s]["shortcut"]["letters"]
        check("routes: %s's coded one-fact shortcut, with the other steps right, misses the call" % who,
              sh != GOLD_LETTERS, sh)
    fr = re.search(r"## Final Recommendation\n(.*?)\n## ", SUB, re.S).group(1)
    check("blocks: the Final Recommendation states no figure (a year names the window, nothing else)",
          not re.search(r"\d", re.sub(r"\b20\d\d\b", "", fr)), fr[:80])
    for pre in PRE:
        for b in PRE[pre]:
            pass
    stated = {"%.3f" % F[pre][NAME[b]] for pre in PRE for b in PRE[pre]}
    check("blocks: all sixteen graded figures stated in the answer blocks at three decimals",
          all(s in SUB for s in stated), [s for s in stated if s not in SUB])


# ---------------------------------------------------------------------------------------------- the golden files
def golden():
    csvp = os.path.join(GOLDEN, deliver.FILES["csv"])
    g = pd.read_csv(csvp, dtype=str)
    cols = ["Book code", "Book", "Repayment type", "Performing balance (AUD)", "Twelve-month default rate (per cent)",
            "Loss given default (per cent)", "Expected credit loss (AUD)", "Allowance carried (AUD)", "Action"]
    check("golden csv: the schedule's columns, one row per book and repayment type (10)", list(g.columns) == cols
          and len(g) == 10, list(g.columns))
    num = lambda c: g[c].str.replace(",", "").astype(float)
    ecl = num("Expected credit loss (AUD)")
    calc = (num("Performing balance (AUD)") * num("Twelve-month default rate (per cent)") / 100
            * num("Loss given default (per cent)") / 100).round(2)
    check("golden csv: every line's loss is its balance times its rate times the book's loss given default",
          bool((np.abs(ecl - calc) < 0.011).all()))
    bk = g.assign(e=ecl, c=num("Allowance carried (AUD)")).groupby("Book").agg(e=("e", "sum"), c=("c", "first"),
                                                                             a=("Action", "first"))
    acts = {r.Index: call_of(r.e / r.c) for r in bk.itertuples()}
    check("golden csv: every book's action recomputes from its lines against its carried allowance and is the call",
          all({"release": "Release", "hold": "Hold", "top up": "Top up"}[acts[NAME[b]]] == bk.loc[NAME[b], "a"]
              and acts[NAME[b]] == F["call"][NAME[b]] for b in BOOKS))
    rates = {(r["Book"], r["Repayment type"]): float(r["Twelve-month default rate (per cent)"]) for _, r in g.iterrows()}
    ok = all(abs(rates[(NAME[b], "Principal and interest")] - F["pd_pi"][NAME[b]]) < 0.0005 for b in BOOKS) and all(
        abs(rates[(NAME[b], "Interest only")] - F["pd_io"][NAME[b]]) < 0.0005 for b in IO_BOOKS)
    check("golden csv: the ten rates are figures.json's", ok)
    wb = openpyxl.load_workbook(os.path.join(GOLDEN, deliver.FILES["wb"]), data_only=True)
    first = wb.worksheets[0]
    txt = " ".join(str(c.value) for row in first.iter_rows() for c in row if c.value is not None)
    check("golden workbook: the call on the first sheet, naming the route it rejects", "history" in txt.lower()
          and all(NAME[b] in txt for b in BOOKS) and first.title == "Review", first.title)
    vals = {round(float(c.value), 3) for ws in wb.worksheets for row in ws.iter_rows() for c in row
            if isinstance(c.value, (int, float)) and not isinstance(c.value, bool)}
    wb.close()
    want = {round(F[pre][NAME[b]], 3) for pre in PRE for b in PRE[pre]}
    check("golden workbook: all sixteen graded figures carried as numbers", want <= vals, sorted(want - vals))
    wb = openpyxl.load_workbook(os.path.join(GOLDEN, deliver.FILES["wb"]))       # styles read back cell by cell (H1)
    broken, heads = [], []
    for ws in wb.worksheets:
        for row in ws.iter_rows():
            for c in row:
                try:
                    look = (c.font.name, c.font.b, c.font.color.rgb if c.font.color is not None else None,
                            c.fill.fgColor.rgb, c.border.bottom.style, c.border.bottom.color.rgb
                            if c.border.bottom.color is not None else None, c.number_format, c.alignment.horizontal)
                except Exception as e:
                    broken.append((ws.title, c.coordinate, type(e).__name__))
                    continue
                if str(look[3]).upper().endswith("1F3864"):
                    heads.append((ws.title, c.coordinate, look))
    wb.close()
    off = [h for h in heads if not (h[2][1] and str(h[2][2]).upper().endswith("FFFFFF") and h[2][4] == "thin"
                                    and str(h[2][5]).upper().endswith("BFBFBF"))]
    check("golden workbook: every cell's font, fill, border, number format and alignment resolve, and every header "
          "cell (%d, on %d sheets) keeps its white bold type, its navy fill and its rule" % (
              len(heads), len({h[0] for h in heads})), not broken and heads and not off, (broken[:3], off[:3]))


def main():
    t0 = time.time()
    usable = inputs()
    Wf, Wp, PP, info = world()
    process(usable)
    documents(usable)
    forks(Wp, PP)
    figures()
    golden()
    bar(usable)
    print("%s  %d checks, %d FAIL, %.0f s" % ("PASS" if not FAILS else "FAIL", COUNT[0], len(FAILS), time.time() - t0))
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
