#!/usr/bin/env python3
"""Independent verifier for ag_task12 (architecture 9: Coralhaven bids on six Nordbrandt SME lots).

Reads only the bundle: ../target.zip (members read through zipfile), ../golden.zip and ../submission.md for read-back,
and figures.json only for the final comparison. Imports no generator module. Its own code path: CSV parsing with the
term sheet's record rules (4.1 statuses taken from the PDF text, a repeated record id counted once, AUD prefixes,
separators, ISO and day/month/year dates), its own Newton logit, its own least squares, its own index interpolation.
Every terms constant (Schedule A, Schedule B, costs, sale lag, cut-off, FY2028, the nine-month FY2027) is read from
the shipped files; the outage months come from the feed delivery log and the pilot months from the arm list.

Method (learned from DESIGN_NOTE.md and the estimators, re-implemented here):
  Step 1  logit of the panel default flag on lot, division, log revenue, GDP growth, cash rate change, TWI log change
          and signed net FX share x (1 - forward cover) x TWI log change; FY2028 scored with Schedule B, the tape
          revenue, the FY2026 net share (annualised FY2027 year to date when no FY2026 year) and the cover that the
          register's contracts maturing in FY2028 still give; lot PD is the limit-weighted mean.
  Step 2  sale price over the indexed latest valuation regressed on the latest and previous valuations with an ageing
          term (grid over the ageing rate, least squares on the origination scale); current valuations unanchored,
          indexed to the twelve FY2029 sale months, sale ratio and ageing applied, net of 3.5% plus AUD 15,000, shortfall
          below limit, limit-weighted.
  Step 3  drawdown share to default regressed on connection, feed-delivered share and alerts-withheld share of the six
          months before default, and division; FY2028 scored with both shares at nil; EAD is drawn plus the predicted
          share of undrawn limit, clipped to [0, 1], summed by lot.

Prints a PASS line per assertion and ends with INDEPENDENT VERIFY PASS; exits 1 on any failure.
"""
import ast
import csv
import io
import json
import math
import os
import re
import sys
import time
import zipfile

import numpy as np
import openpyxl
import pypdf

T0 = time.time()
HERE = os.path.dirname(os.path.abspath(__file__))
TASK = os.path.abspath(os.path.join(HERE, ".."))
TARGET_ZIP = os.path.join(TASK, "target.zip")
GOLDEN_ZIP = os.path.join(TASK, "golden.zip")
SUBMISSION = os.path.join(TASK, "submission.md")
FIGURES = os.path.join(HERE, "figures.json")
FORBIDDEN = {"sim", "estimators", "packio", "core", "world", "pack", "docs", "figures", "goldens", "writeup",
             "corelib", "checks", "analysis", "build", "make"}
LOTS = ("L1", "L2", "L3", "L4", "L5", "L6")
REL_TOL = 1e-6

N_PASS = 0
FAILS = []


def check(name, ok, detail=""):
    global N_PASS
    if ok:
        N_PASS += 1
        print("PASS  %s%s" % (name, ("  [" + detail + "]") if detail else ""))
    else:
        FAILS.append(name)
        print("FAIL  %s%s" % (name, ("  [" + detail + "]") if detail else ""))


def rel(a, b):
    return abs(a - b) / max(abs(b), 1e-300)


def shown(value, dec):
    return "%.*f" % (dec, value)


# ===================================================================== bundle readers

ZT = zipfile.ZipFile(TARGET_ZIP)
ZNAMES = set(ZT.namelist())


def read_csv(name):
    with ZT.open(name) as fh:
        return list(csv.reader(io.TextIOWrapper(fh, encoding="utf-8", newline="")))


def num(s):
    s = s.strip().replace("AUD", "").replace(",", "").replace(" ", "")
    return float(s) if s else None


def month_of(s):
    """Absolute month number y*12 + (m - 1) from ISO yyyy-mm-dd, yyyy-mm or dd/mm/yyyy."""
    s = s.strip()
    if not s:
        return None
    m = re.fullmatch(r"(\d{4})-(\d{2})(?:-(\d{2}))?", s)
    if m:
        return int(m.group(1)) * 12 + int(m.group(2)) - 1
    m = re.fullmatch(r"(\d{1,2})/(\d{1,2})/(\d{4})", s)
    if m:
        return int(m.group(3)) * 12 + int(m.group(2)) - 1
    raise ValueError("unreadable date %r" % s)


def M(y, mo):
    return y * 12 + mo - 1


def lot_of(s):
    s = s.strip().upper()
    assert s.startswith("LOT"), s
    return "L" + s[3:]


def fy_of(s):
    return int(s.strip().upper().replace("FY", ""))


# ===================================================================== the term sheet (terms read, never assumed)

pdf_name = [n for n in ZNAMES if n.lower().endswith(".pdf") and "term_sheet" in n.lower()]
check("term sheet PDF present in target.zip", len(pdf_name) == 1, str(pdf_name))
TS = " ".join(p.extract_text() for p in pypdf.PdfReader(io.BytesIO(ZT.read(pdf_name[0]))).pages)
TS = re.sub(r"\s+", " ", TS)

m = re.search(r"A record counts when its status is (.+?)\. Rows marked (.+?) do not count", TS)
check("term sheet 4.1 status lists extracted", m is not None)
KEEP = set(re.split(r", | or ", m.group(1).strip()))
VOID = set(re.split(r", | or ", m.group(2).strip()))
check("4.1 keep list (positive control: FINAL, SETTLED, PERFORMING present; 8 statuses)",
      {"FINAL", "SETTLED", "PERFORMING"} <= KEEP and len(KEEP) == 8, ",".join(sorted(KEEP)))
check("4.1 void list disjoint from the keep list (positive control: 4 void statuses read)",
      len(VOID) == 4 and not (KEEP & VOID), ",".join(sorted(VOID)))
check("4.1 one record per repeated identifier",
      "A record identifier that appears more than once is one record" in TS)

SCHED_A = {}
for lot, c in re.findall(r"Lot (\d) [A-Z][A-Za-z ]+? (?:NSW|VIC|QLD|WA|SA) (\d+\.\d{2})", TS):
    SCHED_A["L" + lot] = float(c)
check("Schedule A read for six lots", sorted(SCHED_A) == list(LOTS), str(SCHED_A))

m = re.search(r"realisation costs of ([\d.]+) percent of the price plus AUD ([\d,]+)", TS)
COST_PCT, COST_FIX = float(m.group(1)) / 100.0, float(m.group(2).replace(",", ""))
check("term sheet 3.3 costs read", (COST_PCT, COST_FIX) == (0.035, 15000.0), "%g, %g" % (COST_PCT, COST_FIX))
check("term sheet 3.3 sale twelve months after the default month, defaults even over FY2028",
      "sold by the receiver twelve months after the default month" in TS
      and "defaults falling evenly across the twelve months of FY2028" in TS)
check("term sheet 1.3 FY2028 is 1 July 2027 to 30 June 2028",
      "FY2028 is the financial year from 1 July 2027 to 30 June 2028" in TS)
check("term sheet 1.2 cut-off 31 March 2027", "drawn as at 31 March 2027" in TS)
check("term sheet 4.2 FY2027 settlements run 1 July 2026 to the cut-off",
      "FY2027 run from 1 July 2026 to the cut-off" in TS)
check("term sheet 3.5 no LedgerLink data reaches Coralhaven in FY2028",
      "no LedgerLink data will reach any Coralhaven system during FY2028" in TS)
check("term sheet 2.1 bid when ECL is below contribution", "expected credit loss is below its FY2028 contribution" in TS)
m = re.search(r"Trade-weighted index, financial-year average ([\d.]+) ([\d.]+)", TS)
TWI27_TS, TWI28_TS = float(m.group(1)), float(m.group(2))
m = re.search(r"Real GDP growth \(%\) ([\-\d.]+) ([\-\d.]+)", TS)
GDP28_TS = float(m.group(2))
m = re.search(r"over the year \(pp\) ([\-\d.]+) ([\-\d.]+)", TS)
CASH28_TS = float(m.group(2))

FY28_LO, FY28_HI = M(2027, 7), M(2028, 6)
CUTOFF = M(2027, 3)
FY27_MONTHS = CUTOFF - M(2026, 7) + 1          # nine months to the cut-off
SALE_MONTHS = list(range(FY28_LO + 12, FY28_HI + 13))
check("FY2027 year to date is nine months; twelve sale months July 2028 to June 2029",
      FY27_MONTHS == 9 and len(SALE_MONTHS) == 12 and SALE_MONTHS[0] == M(2028, 7) and SALE_MONTHS[-1] == M(2029, 6))

# ===================================================================== record scoping (4.1)

SCOPED = {}
COUNTS = {}


def scoped(name):
    """Rows of a file with a status column: a repeated id kept once, status in the 4.1 keep list."""
    if name in SCOPED:
        return SCOPED[name]
    rows = read_csv(name)
    hdr = rows[0]
    sc = [k for k, h in enumerate(hdr) if h.endswith("status")]
    assert len(sc) == 1, (name, hdr)
    sc = sc[0]
    first, dup, void, kept, differing = {}, 0, 0, [], 0
    for r in rows[1:]:
        if r[0] in first:
            dup += 1
            differing += first[r[0]] != r
            continue
        first[r[0]] = r
        if r[sc].strip() in KEEP:
            kept.append(r)
        else:
            assert r[sc].strip() in VOID, (name, r[sc])
            void += 1
    COUNTS[name] = {"raw": len(rows) - 1, "repeated_ids": dup, "status_excluded": void, "kept": len(kept),
                    "differing_repeats": differing}
    SCOPED[name] = (hdr, kept)
    return SCOPED[name]


def col(hdr, name):
    return hdr.index(name)


# ===================================================================== macro series

rows = read_csv("macro_financial_year_series.csv")
h = rows[0]
MACRO = {}
for r in rows[1:]:
    MACRO[fy_of(r[0])] = (num(r[col(h, "real_gdp_growth_pct")]), num(r[col(h, "cash_rate_change_pp")]),
                          num(r[col(h, "trade_weighted_index_avg")]), r[col(h, "basis")].strip())
check("macro FY2028 row equals Schedule B (GDP, cash, TWI) and FY2027 TWI equals Schedule B's FY2027",
      MACRO[2028][:3] == (GDP28_TS, CASH28_TS, TWI28_TS) and MACRO[2027][2] == TWI27_TS,
      "FY2028 %s, FY2027 TWI %s" % (MACRO[2028][:3], MACRO[2027][2]))


def dlog_twi(fy):
    return math.log(MACRO[fy][2] / MACRO[fy - 1][2])


# ===================================================================== the cut-off tape (the population)

h, R = scoped("cutoff_loan_tape_20270331.csv")
TAPE = []
for r in R:
    TAPE.append({"b": r[col(h, "borrower_id")].strip(), "lot": lot_of(r[col(h, "sale_lot")]),
                 "div": r[col(h, "anzsic_division")].strip(), "state": r[col(h, "security_state")].strip(),
                 "ptype": r[col(h, "security_property_type")].strip(),
                 "limit": num(r[col(h, "facility_limit_aud")]), "drawn": num(r[col(h, "drawn_balance_aud")]),
                 "rev": num(r[col(h, "latest_annual_revenue_aud")])})
check("tape borrowers unique (one facility per borrower)", len({t["b"] for t in TAPE}) == len(TAPE), str(len(TAPE)))
CB = np.array([t["b"] for t in TAPE])
C_LOT = np.array([t["lot"] for t in TAPE])
C_DIV = np.array([t["div"] for t in TAPE])
C_LIM = np.array([t["limit"] for t in TAPE])
C_DRAWN = np.array([t["drawn"] for t in TAPE])
C_REV = np.array([t["rev"] for t in TAPE])
check("tape drawn within [0, limit]", bool(np.all((C_DRAWN >= 0) & (C_DRAWN <= C_LIM))))


def wmean_lot(v):
    return {l: float(np.sum(v[C_LOT == l] * C_LIM[C_LOT == l]) / np.sum(C_LIM[C_LOT == l])) for l in LOTS}


# borrower attribute consistency across files (lot, division, limit), so a per-borrower map is well defined
ATTR = {}
CONFLICTS = []


def note_attr(b, key, val):
    d = ATTR.setdefault(b, {})
    if key in d and d[key] != val:
        CONFLICTS.append((b, key, d[key], val))
    d[key] = val


for t in TAPE:
    note_attr(t["b"], "lot", t["lot"])
    note_attr(t["b"], "div", t["div"])
    note_attr(t["b"], "limit", t["limit"])

# ===================================================================== Step 1: PD

h, R = scoped("credit_review_panel_fy2014_fy2026.csv")
P_B, P_FY, P_REV, P_COV, P_Y, P_LOT, P_DIV = [], [], [], [], [], [], []
for r in R:
    b = r[col(h, "borrower_id")].strip()
    P_B.append(b)
    P_FY.append(fy_of(r[col(h, "financial_year")]))
    P_REV.append(num(r[col(h, "annual_revenue_aud")]))
    P_COV.append(float(r[col(h, "fx_forward_cover_ratio")]))
    P_Y.append(int(r[col(h, "default_in_year")]))
    P_LOT.append(lot_of(r[col(h, "sale_lot")]))
    P_DIV.append(r[col(h, "anzsic_division")].strip())
    note_attr(b, "lot", P_LOT[-1])
    note_attr(b, "div", P_DIV[-1])
P_FY = np.array(P_FY)
P_REV = np.array(P_REV)
P_COV = np.array(P_COV)
P_Y = np.array(P_Y, dtype=float)
P_LOT = np.array(P_LOT)
P_DIV = np.array(P_DIV)
check("panel one row per borrower-year", len(set(zip(P_B, P_FY.tolist()))) == len(P_B), str(len(P_B)))

h, R = scoped("trade_settlement_statistics_fy2014_fy2027.csv")
CENTS = {}
ib, ify, idir, iamt = (col(h, "borrower_id"), col(h, "financial_year"), col(h, "direction"),
                       col(h, "settled_aud_equivalent"))
for r in R:
    key = (r[ib].strip(), fy_of(r[ify]))
    c = CENTS.get(key)
    if c is None:
        c = CENTS[key] = [0, 0]
    d = r[idir].strip()
    assert d in ("RECEIPT", "PAYMENT"), d
    c[0 if d == "RECEIPT" else 1] += int(round(num(r[iamt]) * 100))
NET = {k: (c[0] - c[1]) / 100.0 for k, c in CENTS.items()}
GROSS = {k: (c[0] + c[1]) / 100.0 for k, c in CENTS.items()}

h, R = scoped("forward_contract_register_20270331.csv")
COV28 = {}
written_after = 0
for r in R:
    b = r[col(h, "borrower_id")].strip()
    tm = month_of(r[col(h, "trade_date")])
    mm = month_of(r[col(h, "maturity_date")])
    written_after += tm > M(2026, 9)
    if FY28_LO <= mm <= FY28_HI:
        COV28[b] = COV28.get(b, 0.0) + num(r[col(h, "notional_aud")])
check("register: no outstanding contract traded after 30 September 2026 (positive control: %d contracts read)"
      % len(R), written_after == 0 and len(R) > 0)

# historical design: own parametrization (division and lot indicators without a reference level are spanned the
# same way the golden's intercept plus dummies are; centring constants do not change the fitted probabilities)
DIVS = sorted(set(P_DIV) | set(C_DIV))
d_hist = np.array([dlog_twi(f) for f in P_FY])
gdp_hist = np.array([MACRO[f][0] for f in P_FY])
cash_hist = np.array([MACRO[f][1] for f in P_FY])
xnet_hist = np.array([NET.get((b, f), 0.0) for b, f in zip(P_B, P_FY.tolist())]) / P_REV
fx_hist = xnet_hist * (1.0 - P_COV) * d_hist


def design1(lot, div, lrev, gdp, cash, d, fx):
    cols = [(div == v).astype(float) for v in DIVS] + [(lot == l).astype(float) for l in LOTS[1:]]
    cols += [lrev, gdp, cash, d, fx]
    return np.column_stack(cols)


def newton_logit(X, y, tol=1e-13, itmax=60):
    beta = np.zeros(X.shape[1])
    ll_old = -np.inf
    for it in range(itmax):
        eta = X @ beta
        p = 1.0 / (1.0 + np.exp(-eta))
        g = X.T @ (y - p)
        H = (X * (p * (1 - p))[:, None]).T @ X
        step = np.linalg.solve(H, g)
        beta = beta + step
        if np.max(np.abs(step)) < tol:
            return beta, it + 1
    return beta, itmax


X1 = design1(P_LOT, P_DIV, np.log(P_REV), gdp_hist, cash_hist, d_hist, fx_hist)
beta1, it1 = newton_logit(X1, P_Y)
check("Step 1 logit converged (Newton, step below 1e-13)", it1 < 60, "%d iterations" % it1)

# FY2028 scoring
x27 = np.array([NET.get((b, 2027), 0.0) for b in CB]) / (C_REV * FY27_MONTHS / 12.0)
has26 = np.array([(b, 2026) in NET for b in CB])
x26 = np.where(has26, np.array([NET.get((b, 2026), 0.0) for b in CB]) / C_REV, x27)
expo = np.abs(x26) * C_REV
cov_amt = np.array([COV28.get(b, 0.0) for b in CB])
h28 = np.where(expo > 0, np.minimum(cov_amt / np.where(expo > 0, expo, 1.0), 1.0), 0.0)
d28 = math.log(MACRO[2028][2] / MACRO[2027][2])
n = len(TAPE)
Xc1 = design1(C_LOT, C_DIV, np.log(C_REV), np.full(n, MACRO[2028][0]), np.full(n, MACRO[2028][1]),
              np.full(n, d28), x26 * (1.0 - h28) * d28)
pd_c = 1.0 / (1.0 + np.exp(-(Xc1 @ beta1)))
PD = {l: 100.0 * v for l, v in wmean_lot(pd_c).items()}
H28_LOT = wmean_lot(h28)
last26 = {}
for k in np.where(P_FY == 2026)[0]:
    last26[P_B[k]] = P_COV[k]
COV26_LOT = wmean_lot(np.array([last26.get(b, 0.0) for b in CB]))
FX_COEF = float(beta1[-1])

# ===================================================================== Step 2: LGD

h, R = scoped("collateral_valuation_history.csv")
VALS = {}
VPROP = {}
for r in R:
    b = r[col(h, "borrower_id")].strip()
    VALS.setdefault(b, []).append((month_of(r[col(h, "valuation_date")]), num(r[col(h, "assessed_value_aud")])))
    pr = (r[col(h, "property_type")].strip(), r[col(h, "state")].strip())
    if b in VPROP and VPROP[b] != pr:
        CONFLICTS.append((b, "property", VPROP[b], pr))
    VPROP[b] = pr
for v in VALS.values():
    v.sort()
n_late_val = sum(1 for v in VALS.values() for mm, _ in v if mm > CUTOFF)
max_val = max(v[-1][0] for v in VALS.values())
check("no valuation dated after the cut-off", n_late_val == 0,
      "%d valuations after March 2027, latest %04d-%02d" % (n_late_val, max_val // 12, max_val % 12 + 1))
for t in TAPE:
    if t["b"] in VPROP and VPROP[t["b"]] != (t["ptype"], t["state"]):
        CONFLICTS.append((t["b"], "tape property", VPROP[t["b"]], (t["ptype"], t["state"])))

LEVELS = {}
for f in ("cre_capital_value_index_quarterly.csv", "cre_index_projection_2027q2_2029q2.csv"):
    rows = read_csv(f)
    for r in rows[1:]:
        q = re.fullmatch(r"(\d{4})Q([1-4])", r[0].strip())
        Q = int(q.group(1)) * 4 + int(q.group(2)) - 1
        key = (r[1].strip(), r[2].strip())
        assert Q not in LEVELS.setdefault(key, {}), ("quarter twice", key, Q)
        LEVELS[key][Q] = float(r[3])
Q0 = min(min(v) for v in LEVELS.values())
Q1 = max(max(v) for v in LEVELS.values())
check("CRE index history plus projection contiguous for every type and state, through the June 2029 quarter",
      all(sorted(v) == list(range(Q0, Q1 + 1)) for v in LEVELS.values()) and Q1 == 2029 * 4 + 1,
      "%d series, %d quarters" % (len(LEVELS), Q1 - Q0 + 1))
LV = {k: np.array([v[q] for q in range(Q0, Q1 + 1)]) for k, v in LEVELS.items()}
NQ = Q1 - Q0 + 1


def idx(key, mon):
    """Index at a month: linear between quarter mid-months (the mid-month of quarter Q is month 3Q + 1)."""
    qf = (mon - 1) / 3.0 - Q0
    qf = min(max(qf, 0.0), NQ - 1.0)
    lo = int(math.floor(qf))
    hi = min(lo + 1, NQ - 1)
    fr = qf - lo
    a = LV[key]
    return a[lo] * (1 - fr) + a[hi] * fr


h, R = scoped("workout_realisations.csv")
DISP = []
for r in R:
    b = r[col(h, "borrower_id")].strip()
    note_attr(b, "limit", num(r[col(h, "facility_limit_aud")]))
    if r[col(h, "workout_status")].strip() != "SOLD":
        continue
    dm = month_of(r[col(h, "default_date")])
    sm = month_of(r[col(h, "sale_settlement_date")])
    S = num(r[col(h, "gross_sale_price_aud")])
    trail = [v for v in VALS[b] if v[0] <= dm]
    assert trail, b
    key = VPROP[b]
    mK, AK = trail[-1]
    m0, A0 = trail[0]
    AK1 = trail[-2][1] if len(trail) >= 2 else None
    DISP.append((sm, mK, AK, AK1, A0, S * idx(key, mK) / idx(key, sm)))
nD = len(DISP)
g_age = np.array([(d[0] - d[1]) / 12.0 for d in DISP])
A0v = np.array([d[4] for d in DISP])
lat = np.array([d[2] for d in DISP]) / A0v                                          # latest over origination
prev = np.array([(d[3] if d[3] is not None else d[2]) for d in DISP]) / A0v         # previous (or latest) over origination
tgt = np.array([d[5] for d in DISP]) / A0v                                           # sale indexed to the latest valuation month


def fit_two_reading(sel):
    best = None
    for k in range(161):                                    # ageing rate grid -0.020 to 0.060 a year, step 0.0005
        dl = -0.02 + k * 0.0005
        f = np.exp(-dl * g_age[sel])
        A = np.column_stack([f * lat[sel], f * prev[sel]])
        coef = np.linalg.lstsq(A, tgt[sel], rcond=None)[0]
        sse = float(np.sum((tgt[sel] - A @ coef) ** 2))
        if best is None or sse < best[0]:
            best = (sse, dl, coef)
    _, dl, (c1, c2) = best
    return c1 + c2, (c1 + c2) / c1, dl


PHI, WFRESH, AGE = fit_two_reading(np.ones(nD, dtype=bool))
R_c = np.empty(n)
anch_c = np.zeros(n, dtype=bool)
for k, t in enumerate(TAPE):
    tr = VALS[t["b"]]
    key = VPROP[t["b"]]
    mK, AK = tr[-1]
    if len(tr) >= 2:
        VK = (AK - (1 - WFRESH) * tr[-2][1]) / WFRESH
        anch_c[k] = True
    else:
        VK = AK
    IK = idx(key, mK)
    Vs = sum(VK * idx(key, sm) / IK * math.exp(-AGE * (sm - mK) / 12.0) for sm in SALE_MONTHS) / len(SALE_MONTHS)
    R_c[k] = PHI * Vs * (1 - COST_PCT) - COST_FIX
short = np.maximum(0.0, C_LIM - R_c)
LGD = {l: float(100.0 * short[C_LOT == l].sum() / C_LIM[C_LOT == l].sum()) for l in LOTS}

# ===================================================================== Step 3: EAD

h, R = scoped("ledgerlink_consent_register.csv")
CONS = {}
for r in R:
    b = r[col(h, "borrower_id")].strip()
    assert b not in CONS, ("two consents", b)
    CONS[b] = (r[col(h, "source_platform")].strip(), month_of(r[col(h, "consent_granted")]))
rows = read_csv("collections_alert_pilot_2024_assignment.csv")
ARM = {}
pil_windows = set()
for r in rows[1:]:
    ARM[r[0].strip()] = r[1].strip()
    pil_windows.add((month_of(r[2]), month_of(r[3])))
check("pilot arm list: one window for every borrower, two arms", len(pil_windows) == 1
      and set(ARM.values()) == {"WITHHELD", "CONTROL"}, str(sorted(set(ARM.values()))))
PIL_S, PIL_E = pil_windows.pop()

rows = read_csv("ledgerlink_feed_delivery_log_monthly.csv")
FEED = {}
for r in rows[1:]:
    FEED.setdefault(month_of(r[0]), {}).setdefault(r[1].strip(), {})[r[2].strip()] = int(r[3])
months = sorted(FEED)
plats = sorted({p for v in FEED.values() for p in v})
zero = {p: [mm for mm in months if p in FEED[mm] and sum(FEED[mm][p].values()) == 0] for p in plats}
dark = [p for p in plats if zero[p]]
check("feed log: exactly one platform has months with nothing delivered to any system", dark == ["Tallyo"],
      str({p: len(z) for p, z in zero.items()}))
OUT = zero["Tallyo"]
OUT_S, OUT_E = OUT[0], OUT[-1]
check("Tallyo zero months form one contiguous block (February 2022 to March 2023)",
      OUT == list(range(OUT_S, OUT_E + 1)) and (OUT_S, OUT_E) == (M(2022, 2), M(2023, 3)),
      "%d months" % len(OUT))
check("positive control: other platforms deliver to every system during the Tallyo outage",
      all(all(v > 0 for v in FEED[mm][p].values()) for mm in OUT for p in plats if p != "Tallyo" and p in FEED[mm]))

h, R = scoped("defaulted_revolving_facilities.csv")
F_B, F_DM, F_L, F_D12, F_DD, F_DIV = [], [], [], [], [], []
for r in R:
    b = r[col(h, "borrower_id")].strip()
    F_B.append(b)
    F_DM.append(month_of(r[col(h, "default_date")]))
    F_L.append(num(r[col(h, "facility_limit_aud")]))
    F_D12.append(num(r[col(h, "drawn_balance_12m_before_default_aud")]))
    F_DD.append(num(r[col(h, "drawn_balance_at_default_aud")]))
    F_DIV.append(r[col(h, "anzsic_division")].strip())
    note_attr(b, "lot", lot_of(r[col(h, "sale_lot")]))
    note_attr(b, "div", F_DIV[-1])
    note_attr(b, "limit", F_L[-1])
F_DM = np.array(F_DM)
F_L, F_D12, F_DD = np.array(F_L), np.array(F_D12), np.array(F_DD)
F_DIV = np.array(F_DIV)
ccf = (F_DD - F_D12) / (F_L - F_D12)
WIN = 6
nF = len(F_B)
f_cm = np.array([CONS[b][1] if b in CONS else -1 for b in F_B])
f_pl = [CONS[b][0] if b in CONS else "" for b in F_B]
f_arm = [ARM.get(b, "") for b in F_B]
conn_at = (f_cm >= 0) & (f_cm <= F_DM)
fa = np.zeros(nF)
pw = np.zeros(nF)
ov = np.zeros(nF)
for k in range(nF):
    if f_cm[k] < 0:
        continue
    for mm in range(F_DM[k] - WIN, F_DM[k]):
        if mm < f_cm[k]:
            continue
        if f_pl[k] == "Tallyo" and OUT_S <= mm <= OUT_E:
            ov[k] += 1
        else:
            fa[k] += 1
            if f_arm[k] == "WITHHELD" and PIL_S <= mm <= PIL_E:
                pw[k] += 1
fa /= WIN
pw /= WIN
DIVS3 = sorted(set(F_DIV) | set(C_DIV))
X3 = np.column_stack([(F_DIV == v).astype(float) for v in DIVS3] + [conn_at.astype(float), fa, pw])
b3 = np.linalg.lstsq(X3, ccf, rcond=None)[0]
c_cm = np.array([CONS[b][1] if b in CONS else -1 for b in CB])
conn_c = (c_cm >= 0) & (c_cm <= CUTOFF)
ccf_c = np.array([b3[DIVS3.index(v)] for v in C_DIV]) + b3[len(DIVS3)] * conn_c
ead_c = C_DRAWN + np.clip(ccf_c, 0.0, 1.0) * (C_LIM - C_DRAWN)
EAD = {l: float(ead_c[C_LOT == l].sum() / 1e6) for l in LOTS}
B_CONN, B_FEED = float(b3[len(DIVS3)]), float(b3[len(DIVS3) + 1])
full_out = conn_at & (fa == 0) & (ov >= WIN)
feed_on = conn_at & (fa >= 0.999) & (pw == 0)
DELTA_FULL = float(ccf[full_out].mean() - ccf[feed_on].mean())
f_arm_a = np.array(f_arm)
in_pil = conn_at & (F_DM - 1 >= PIL_S) & (F_DM - WIN <= PIL_E) & (f_arm_a != "")
RCT = float(ccf[in_pil & (f_arm_a == "WITHHELD")].mean() - ccf[in_pil & (f_arm_a == "CONTROL")].mean())

check("borrower lot, division, limit and property agree across every file that carries them",
      not CONFLICTS, "%d conflicts %s" % (len(CONFLICTS), CONFLICTS[:3]))

# ===================================================================== the call

ECL = {l: PD[l] / 100.0 * LGD[l] / 100.0 * EAD[l] for l in LOTS}
BID = [l for l in LOTS if ECL[l] < SCHED_A[l]]
DECLINE = [l for l in LOTS if l not in BID]
HEAD = {l: SCHED_A[l] - ECL[l] for l in LOTS}
print("recomputed  PD  %s" % "  ".join("%s %.4f" % (l, PD[l]) for l in LOTS))
print("recomputed  LGD %s" % "  ".join("%s %.4f" % (l, LGD[l]) for l in LOTS))
print("recomputed  EAD %s" % "  ".join("%s %.3f" % (l, EAD[l]) for l in LOTS))
print("recomputed  ECL %s  bid %s" % ("  ".join("%s %.4f" % (l, ECL[l]) for l in LOTS), BID))
check("bid rule margin: no lot within AUD 0.01M of its line (the call is not a rounding artefact)",
      min(abs(v) for v in HEAD.values()) > 0.01, "min |headroom| %.4f" % min(abs(v) for v in HEAD.values()))

# ===================================================================== figures.json comparison

FJ = json.load(open(FIGURES, encoding="utf-8"))
drift = {}
for key, mine in (("pd_golden", PD), ("lgd_golden", LGD), ("ead_golden", EAD)):
    dmax = max(rel(mine[l], FJ[key][l]) for l in LOTS)
    drift[key] = dmax
    check("%s equals figures.json for L1..L6 (relative %.0e)" % (key, REL_TOL), dmax < REL_TOL, "max drift %.2e" % dmax)
check("bid set equals figures.json call_bid exactly", BID == FJ["call_bid"], "%s vs %s" % (BID, FJ["call_bid"]))
check("decline set equals figures.json call_decline exactly", DECLINE == FJ["call_decline"])
check("ECL equals figures.json ecl.golden", max(rel(ECL[l], FJ["ecl"]["golden"][l]) for l in LOTS) < REL_TOL)
check("Schedule A from the PDF equals figures.json c_lot", all(SCHED_A[l] == FJ["c_lot"][l] for l in LOTS))
for f, c in sorted(FJ["counts"].items()):
    scoped(f)
    mine = {k: COUNTS[f][k] for k in ("raw", "repeated_ids", "status_excluded", "kept")}
    check("record counts %s (raw/dup/void/kept) equal figures.json" % f, mine == c,
          "%d/%d/%d/%d" % tuple(mine.values()))
    check("repeated ids in %s are byte-identical repeats (dedup order cannot matter)" % f,
          COUNTS[f]["differing_repeats"] == 0)
check("panel rows used, defaulted facilities used, current facilities equal figures.json",
      (len(P_Y), nF, n) == (FJ["n_panel"], FJ["n_defaulted_facilities"], FJ["n_current"]), "%d, %d, %d" % (len(P_Y), nF, n))
check("Step 1 FX interaction coefficient equals figures.json", rel(FX_COEF, FJ["s1"]["coef"][
    "net FX share x (1 - cover) x TWI log change"]) < REL_TOL, "%.6f" % FX_COEF)
check("Step 2 sale ratio, fresh weight and ageing equal figures.json",
      rel(PHI, FJ["s2"]["phi"]) < REL_TOL and rel(WFRESH, FJ["s2"]["fresh_weight"]) < REL_TOL
      and abs(AGE - FJ["s2"]["ageing_per_year"]) < 1e-12 and nD == FJ["s2"]["n_disposals"],
      "phi %.6f w %.6f age %.4f n %d" % (PHI, WFRESH, AGE, nD))
check("Step 3 connection and feed coefficients equal figures.json",
      rel(B_CONN, FJ["s3"]["coef"]["connected"]) < REL_TOL and rel(B_FEED, FJ["s3"]["coef"]["feed delivered share"]) < REL_TOL,
      "conn %.6f feed %.6f" % (B_CONN, B_FEED))

# ===================================================================== read-back: golden.zip workbook

ZG = zipfile.ZipFile(GOLDEN_ZIP)
gnames = ZG.namelist()
xl = [g for g in gnames if g.lower().endswith(".xlsx")]
check("golden.zip holds exactly one workbook and nothing else (positive control: the workbook found)",
      len(xl) == 1 and len(gnames) == 1, str(gnames))
WB = openpyxl.load_workbook(io.BytesIO(ZG.read(xl[0])), data_only=True)
check("workbook opens on the Bid Call tab", WB.sheetnames[0] == "Bid Call", str(WB.sheetnames))
ws = WB["Bid Call"]
DEC = {"0.00": 2, "0.0": 1, "#,##0.0": 1, "0.000": 3, "0.000;[Red]-0.000": 3, "0.0000": 4, "0.0%": None}


def cell_ok(c, mine, label):
    d = DEC[c.number_format]
    ok = isinstance(c.value, float) and rel(c.value, mine) < REL_TOL and shown(c.value, d) == shown(mine, d)
    check("workbook %s %s %s displays %s" % (c.parent.title, c.coordinate, label, shown(mine, d)), ok,
          "cell %r" % (c.value,))


rowmap = {}
for r in range(1, ws.max_row + 1):
    v = ws.cell(r, 1).value
    if isinstance(v, str) and re.fullmatch(r"Lot \d", v):
        rowmap["L" + v[-1]] = r
check("Bid Call carries one row per lot", sorted(rowmap) == list(LOTS))
for l in LOTS:
    r = rowmap[l]
    cell_ok(ws.cell(r, 4), PD[l], "%s PD" % l)
    cell_ok(ws.cell(r, 5), LGD[l], "%s LGD" % l)
    cell_ok(ws.cell(r, 6), EAD[l], "%s EAD" % l)
    cell_ok(ws.cell(r, 7), ECL[l], "%s ECL" % l)
    check("workbook Bid Call %s contribution %.2f and call %s" % (l, SCHED_A[l], "Bid" if l in BID else "No bid"),
          ws.cell(r, 8).value == SCHED_A[l] and ws.cell(r, 10).value == ("Bid" if l in BID else "No bid"),
          "%r %r" % (ws.cell(r, 8).value, ws.cell(r, 10).value))
call_txt = ws["A4"].value
mb = re.search(r"^Bid for (.+?)\. Do not bid for (.+?):", call_txt)
wb_bid = ["L" + x for x in re.findall(r"Lot (\d)", mb.group(1))] if mb else []
wb_dec = ["L" + x for x in re.findall(r"Lot (\d)", mb.group(2))] if mb else []
check("workbook call sentence names the bid set (positive control for the absence check below)", wb_bid == BID, call_txt)
check("workbook call sentence: no declined lot inside the bid clause, declines named", not (set(wb_bid) & set(DECLINE))
      and wb_dec == DECLINE)
thin_wb = min(LOTS, key=lambda l: abs(HEAD[l]))
m = re.search(r"Closest lot to the line: Lot (\d), headroom AUD ([\d.]+)M", ws["A15"].value or "")
check("workbook closest-lot sentence: lot and headroom", m is not None and "L" + m.group(1) == thin_wb
      and m.group(2) == shown(abs(HEAD[thin_wb]), 3), ws["A15"].value)

ws = WB["PD FY2028"]
for k, l in enumerate(LOTS):
    cell_ok(ws.cell(5 + k, 2), PD[l], "%s PD" % l)
    cell_ok(ws.cell(5 + k, 4), H28_LOT[l], "%s FY2028 cover in force" % l) if ws.cell(5 + k, 4).number_format != "0.0%" \
        else check("workbook PD FY2028 %s cover in force %.1f%%" % (l, 100 * H28_LOT[l]),
                   rel(ws.cell(5 + k, 4).value, H28_LOT[l]) < REL_TOL)
    check("workbook PD FY2028 %s FY2026 cover %.1f%%" % (l, 100 * COV26_LOT[l]), rel(ws.cell(5 + k, 3).value, COV26_LOT[l]) < REL_TOL)
pd_coef = {ws.cell(r, 1).value: ws.cell(r, 2) for r in range(14, ws.max_row + 1) if ws.cell(r, 1).value}
cell_ok(pd_coef["net FX share x (1 - cover) x TWI log change"], FX_COEF, "FX interaction coefficient")
ws = WB["LGD FY2028"]
for k, l in enumerate(LOTS):
    cell_ok(ws.cell(5 + k, 2), LGD[l], "%s LGD" % l)
check("workbook LGD FY2028 disposals used %d" % nD, ws["B14"].value == nD)
cell_ok(ws["B15"], PHI, "sale ratio")
check("workbook LGD FY2028 fresh weight %.3f, ageing %.4f, anchored share %.1f%%" % (WFRESH, AGE, 100 * anch_c.mean()),
      rel(ws["B16"].value, WFRESH) < REL_TOL and abs(ws["B17"].value - AGE) < 1e-12
      and rel(ws["B18"].value, float(anch_c.mean())) < 1e-12)
ws = WB["EAD FY2028"]
for k, l in enumerate(LOTS):
    s = C_LOT == l
    cell_ok(ws.cell(5 + k, 2), EAD[l], "%s EAD" % l)
    cell_ok(ws.cell(5 + k, 3), C_LIM[s].sum() / 1e6, "%s limit" % l)
    cell_ok(ws.cell(5 + k, 4), C_DRAWN[s].sum() / 1e6, "%s drawn" % l)
    check("workbook EAD FY2028 %s connected share %.1f%%" % (l, 100 * conn_c[s].mean()),
          rel(ws.cell(5 + k, 5).value, float(conn_c[s].mean())) < 1e-12)
ead_coef = {ws.cell(r, 1).value: ws.cell(r, 2) for r in range(14, ws.max_row + 1) if ws.cell(r, 1).value}
cell_ok(ead_coef["connected"], B_CONN, "connected")
cell_ok(ead_coef["feed delivered share"], B_FEED, "feed delivered share")
check("workbook EAD FY2028 full-outage defaults %d, outage less feed-on %.4f, pilot effect %.4f, pilot defaults %d"
      % (full_out.sum(), DELTA_FULL, RCT, in_pil.sum()),
      ws["B27"].value == int(full_out.sum()) and rel(ws["B28"].value, DELTA_FULL) < REL_TOL
      and rel(ws["B29"].value, RCT) < REL_TOL and ws["B30"].value == int(in_pil.sum()))
ws = WB["Record Reconciliation"]
for r in range(5, ws.max_row + 1):
    f = ws.cell(r, 1).value
    if not f:
        continue
    c = COUNTS.get(f) or (scoped(f) and COUNTS[f])
    check("workbook Record Reconciliation %s" % f, [ws.cell(r, k).value for k in range(2, 6)]
          == [c["raw"], c["repeated_ids"], c["status_excluded"], c["kept"]])

# ===================================================================== read-back: submission.md

SUB = open(SUBMISSION, encoding="utf-8").read()


def section(title):
    m = re.search(r"^## %s\n(.*?)(?=^## |\Z)" % re.escape(title), SUB, re.S | re.M)
    return m.group(1) if m else ""


FR = section("Final Recommendation").strip()
check("submission has a Final Recommendation", len(FR) > 0)
m = re.match(r"Bid for (.+?); do not bid for (.+?)\.", FR)
fr_bid = ["L" + x for x in re.findall(r"Lot (\d)", m.group(1))] if m else []
fr_dec = ["L" + x for x in re.findall(r"Lot (\d)", m.group(2))] if m else []
check("Final Recommendation first sentence names the bid set (positive control)", fr_bid == BID, str(fr_bid))
check("Final Recommendation: no declined lot in the bid clause; declines named", not (set(fr_bid) & set(DECLINE))
      and fr_dec == DECLINE, str(fr_dec))
per = re.findall(r"Lot (\d) \([^)]*\): probability of default ([\d.]+)%, loss given default ([\d.]+)%, exposure at "
                 r"default AUD ([\d.,]+) million, against a Schedule A contribution of AUD ([\d.]+) million", FR)
check("Final Recommendation states figures for six lots", sorted("L" + p[0] for p in per) == list(LOTS))
for lt, spd, slgd, sead, sc in per:
    l = "L" + lt
    ok = (spd == shown(PD[l], len(spd.split(".")[1])) and slgd == shown(LGD[l], len(slgd.split(".")[1]))
          and sead.replace(",", "") == shown(EAD[l], len(sead.split(".")[1])) and float(sc) == SCHED_A[l])
    check("Final Recommendation %s PD %s%%, LGD %s%%, EAD AUD %s million, contribution %s" % (l, spd, slgd, sead, sc), ok)

SQ = section("Supplementary Questions")
for qn, label, mine, unit in (("1", "probability of default", PD, "%"), ("2", "loss given default", LGD, "%"),
                              ("3", "exposure at default", EAD, " million")):
    blk = re.search(r"^%s\. FY2028 %s by lot.*?(?=^\d\. |\Z)" % (qn, label), SQ, re.S | re.M)
    got = re.findall(r"Lot (\d) \([^)]*\): (?:AUD )?([\d.,]+)%s \(band" % re.escape(unit), blk.group(0)) if blk else []
    check("Supplementary %s: six lots" % qn, sorted("L" + g[0] for g in got) == list(LOTS))
    for lt, s in got:
        s = s.replace(",", "")
        check("Supplementary %s %s %s %s" % (qn, "L" + lt, label, s), s == shown(mine["L" + lt], len(s.split(".")[1])))

SBS = section("Step-by-Step")
for label, mine, unit in (("probability of default", PD, "%"), ("loss given default", LGD, "%"),
                          ("exposure at default", EAD, " million")):
    m = re.search(r"Result: FY2028 %s (.*)" % label, SBS)
    got = re.findall(r"Lot (\d) (?:AUD )?([\d.,]+)%s \(band" % re.escape(unit), m.group(1)) if m else []
    check("Step-by-Step result line %s: six lots at display precision" % label,
          sorted("L" + g[0] for g in got) == list(LOTS)
          and all(s.replace(",", "") == shown(mine["L" + lt], len(s.split(".")[1])) for lt, s in got))
m = re.search(r"Expected credit loss is PD x LGD x EAD.*?: (.*?), against Schedule A", SBS)
got = re.findall(r"Lot (\d) AUD ([\d.]+) million", m.group(1)) if m else []
check("Step-by-Step Combine ECL by lot at display precision", sorted("L" + g[0] for g in got) == list(LOTS)
      and all(s == shown(ECL["L" + lt], len(s.split(".")[1])) for lt, s in got))
m = re.search(r"Bid where expected credit loss is below contribution: (.+?); decline (.+?)\.", SBS)
check("Step-by-Step Combine bid and decline sets", m is not None
      and ["L" + x for x in re.findall(r"Lot (\d)", m.group(1))] == BID
      and ["L" + x for x in re.findall(r"Lot (\d)", m.group(2))] == DECLINE)
m = re.search(r"The thinnest margin is Lot (\d), AUD ([\d.]+) million from its line", SBS)
check("Step-by-Step thinnest margin names the lot closest to its line (same lot as the workbook's Bid Call A15)",
      m is not None and "L" + m.group(1) == thin_wb and m.group(2) == shown(abs(HEAD[thin_wb]), 3),
      "submission says %s; closest by headroom is %s at AUD %.3fM (Lot 6 is closest only as a share of contribution, "
      "%.1f%%)" % (("Lot %s AUD %sM" % m.groups()) if m else "nothing", thin_wb, abs(HEAD[thin_wb]),
                   100 * min(abs(HEAD[l]) / SCHED_A[l] for l in LOTS)))
m = re.search(r"Its coefficient is ([\d.]+)\.", SBS)
check("Step-by-Step FX interaction coefficient", m is not None and m.group(1) == shown(FX_COEF, len(m.group(1).split(".")[1])))
m = re.search(r"Sale over fresh value b1 \+ b2 is ([\d.]+), weight on the fresh view 1 \+ b2/b1 is ([\d.]+), ageing ([\d.]+) a year", SBS)
check("Step-by-Step sale ratio, fresh weight, ageing", m is not None and m.group(1) == shown(PHI, 4)
      and m.group(2) == shown(WFRESH, 3) and m.group(3) == shown(AGE, 4))
m = re.search(r"Join ([\d,]+) receiver sales", SBS)
check("Step-by-Step disposals joined", m is not None and int(m.group(1).replace(",", "")) == nD)
m = re.search(r"\((\d+)% of current facilities\)", SBS)
check("Step-by-Step anchored share of current facilities", m is not None and m.group(1) == shown(100 * anch_c.mean(), 0))
m = re.search(r"whose six window months all sat in it \((\d+)\) draw ([\d.]+) more", SBS)
check("Step-by-Step full-outage defaults and outage difference", m is not None and int(m.group(1)) == int(full_out.sum())
      and m.group(2) == shown(DELTA_FULL, 4))
m = re.search(r"Coefficients: connected ([\-\d.]+), feed delivered ([\-\d.]+)", SBS)
check("Step-by-Step connected and feed coefficients", m is not None and m.group(1) == shown(B_CONN, len(m.group(1).split(".")[1]))
      and m.group(2) == shown(B_FEED, len(m.group(2).split(".")[1])))
loads = re.findall(r"(\w+\.csv) \(([\d,]+) rows; ([\d,]+) repeated ids and ([\d,]+) voided[^;]*; ([\d,]+) used\)", SBS)
check("Step-by-Step load lines carry record counts (positive control: at least 8 found)", len(loads) >= 8, str(len(loads)))
for f, a, b, c, d in loads:
    if f not in COUNTS:
        scoped(f)
    check("Step-by-Step record counts %s" % f, [int(x.replace(",", "")) for x in (a, b, c, d)]
          == [COUNTS[f][k] for k in ("raw", "repeated_ids", "status_excluded", "kept")])

# ===================================================================== no record dated after the cut-off (1.2)

DATE_RX = re.compile(r"(\d{4})-(\d{2})-(\d{2})|(\d{1,2})/(\d{1,2})/(\d{4})|(\d{4})-(\d{2})|(\d{4})Q([1-4])")
EXEMPT = {("forward_contract_register_20270331.csv", "maturity_date"),
          ("cre_index_projection_2027q2_2029q2.csv", "quarter")}
CUT_KEY = (2027, 3, 31)


def date_key(s):
    m = DATE_RX.fullmatch(s.strip())
    if not m:
        return None
    g = m.groups()
    if g[0]:
        return (int(g[0]), int(g[1]), int(g[2]))
    if g[3]:
        return (int(g[5]), int(g[4]), int(g[3]))
    if g[6]:
        return (int(g[6]), int(g[7]), 1)
    return (int(g[8]), 3 * int(g[9]) - 2, 1)          # a quarter dates from its first month


late, scanned, latest, exempt_late = [], 0, (0, 0, 0), 0
for name in sorted(ZNAMES):
    if not name.endswith(".csv"):
        continue
    rows = read_csv(name)
    hdr = rows[0]
    sample = rows[1:400]
    dcols = [k for k in range(len(hdr)) if sum(date_key(r[k]) is not None for r in sample if r[k].strip())
             >= 0.9 * max(1, sum(1 for r in sample if r[k].strip())) and any(r[k].strip() for r in sample)]
    for k in dcols:
        ex = (name, hdr[k]) in EXEMPT
        for r in rows[1:]:
            dk = date_key(r[k])
            if dk is None:
                continue
            if ex:
                exempt_late += dk > CUT_KEY
                continue
            scanned += 1
            latest = max(latest, dk)
            if dk > CUT_KEY:
                late.append((name, hdr[k], r[k]))
late_by = {}
for f_, c_, v_ in late:
    late_by[(f_, c_)] = late_by.get((f_, c_), 0) + 1
check("no shipped CSV record dated after 31 March 2027 outside forward maturities and the CRE projection "
      "(positive control: %d dated cells scanned; %d exempt cells after the cut-off found by the same reader)"
      % (scanned, exempt_late), not late and scanned > 100000 and exempt_late > 0,
      "latest %04d-%02d-%02d; %d late: %s" % (latest + (len(late), "; ".join("%s.%s %d" % (a, b, c) for (a, b), c
                                                                          in sorted(late_by.items())))))

# ===================================================================== independence

src = open(os.path.abspath(__file__), encoding="utf-8").read()
imported = set()
for node in ast.walk(ast.parse(src)):
    if isinstance(node, ast.Import):
        imported |= {a.name.split(".")[0] for a in node.names}
    elif isinstance(node, ast.ImportFrom) and node.module:
        imported.add(node.module.split(".")[0])
check("verify.py imports no generator module (positive control: numpy, openpyxl, pypdf imported)",
      not (imported & FORBIDDEN) and {"numpy", "openpyxl", "pypdf"} <= imported, ",".join(sorted(imported)))
check("no generator module loaded at run time (positive control: numpy loaded)",
      not (FORBIDDEN & set(sys.modules)) and "numpy" in sys.modules)

print("max relative drift vs figures.json: PD %.2e, LGD %.2e, EAD %.2e" % (drift["pd_golden"], drift["lgd_golden"],
                                                                          drift["ead_golden"]))
print("runtime %.1f s, %d assertions passed, %d failed" % (time.time() - T0, N_PASS, len(FAILS)))
if FAILS:
    print("INDEPENDENT VERIFY FAIL: " + "; ".join(FAILS))
    sys.exit(1)
print("INDEPENDENT VERIFY PASS")
