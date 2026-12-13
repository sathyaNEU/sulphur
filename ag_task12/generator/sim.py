#!/usr/bin/env python3
"""Architecture 9 world for ag_task12: Coralhaven Business Finance Corporation's bid for six lots of the Nordbrandt Bank Australia SME book.

One seeded simulation of the seller's records. core.py runs the estimators on these records (never on the truth),
and the pack writer dumps the same records with Layer 1 texture, so every figure reproduces from target/.

Process (who records what, when):
  * Annual credit review panel (borrower x financial year FY2014..FY2026): segment, division, revenue, forward cover
    reported by the seller's treasury system, default flag and date. No field records the borrower's currency
    position.
  * Trade settlement statistics (borrower x FY x currency x direction): foreign-currency receipts and payments the
    seller settled, in AUD equivalent. Only this file carries each borrower's signed net position.
  * Forward register at extract (31 March 2027): contracts outstanding, one per covered calendar quarter. The seller
    wrote no new forwards after it announced its exit (30 September 2026).
  * Collateral valuation history (property x valuation): origination valuation and periodic revaluations, each made
    with the prior figure in the file.
  * Workout realisations: sale date, gross price and realisation costs for defaulted borrowers' properties.
  * CRE capital value index (repeat-sales, constant quality) by type x state, quarterly.
  * LedgerLink consent register (connect date, platform), feed delivery log (daily, platform x consumer), the 2024
    alert pilot assignment, and defaulted revolving facilities (limit, drawn 12 months before, drawn at default).
"""
import math

import numpy as np

SEED = 20270331

LOTS = ("L1", "L2", "L3", "L4", "L5", "L6")
LOT_NAMES = {
    "L1": "Pilbara and Goldfields Trade Services",
    "L2": "Port Botany Import Distributors",
    "L3": "Southbank and Docklands Professional Firms",
    "L4": "Darling Downs Agribusiness Processors",
    "L5": "Adelaide and Hunter Manufacturers",
    "L6": "Moreton Bay Retail Wholesalers",
}
LOT_STATE = {"L1": "WA", "L2": "NSW", "L3": "VIC", "L4": "QLD", "L5": "SA", "L6": "QLD"}
STATES = ("NSW", "VIC", "QLD", "WA", "SA")
PTYPES = ("IND", "OFF", "RET", "MXD")
DIVS = ("A", "B", "C", "E", "F", "G", "I", "M")  # ANZSIC divisions

# ---------------------------------------------------------------- macro (financial-year averages)
FY_HIST = list(range(2014, 2027))                      # FY2014..FY2026 complete review years
TWI = {2013: 77.0, 2014: 71.0, 2015: 66.0, 2016: 61.5, 2017: 64.8, 2018: 64.6, 2019: 61.6, 2020: 59.6,
       2021: 65.9, 2022: 63.6, 2023: 61.4, 2024: 60.6, 2025: 59.8, 2026: 60.9, 2027: 61.5}
TWI_FY28 = 67.9
GDP = {2014: 2.6, 2015: 2.3, 2016: 2.8, 2017: 2.0, 2018: 2.9, 2019: 1.9, 2020: -0.3, 2021: 3.9, 2022: 3.6,
       2023: 2.7, 2024: 1.4, 2025: 1.3, 2026: 1.9, 2027: 2.0}
CASH_CHG = {2014: -0.25, 2015: -0.50, 2016: -0.25, 2017: -0.25, 2018: 0.0, 2019: 0.0, 2020: -1.25, 2021: -0.15,
            2022: 0.75, 2023: 3.25, 2024: 0.25, 2025: -0.25, 2026: -0.50, 2027: -0.25}
GDP_FY28 = 2.3
CASH_CHG_FY28 = -0.25


def dtwi(fy):
    return math.log(TWI[fy] / TWI[fy - 1])


DTWI_FY28 = math.log(TWI_FY28 / TWI[2027])

# ---------------------------------------------------------------- Step 1 truth (default process)
A0 = -3.95
A_LOT = {"L1": 0.05, "L2": 0.00, "L3": -0.10, "L4": 0.10, "L5": 0.05, "L6": 0.08}
A_DIV = {"A": 0.10, "B": 0.05, "C": 0.00, "E": 0.15, "F": 0.05, "G": 0.10, "I": 0.05, "M": -0.15}
B_SIZE = -0.18
B_GDP = -0.10
B_RATE = 0.12
GAMMA = 34.0            # logit per unit of (net unhedged FX share x TWI log change)
YEAR_SD = 0.02
# currency profile mix (exporter, importer, domestic) and forward tenor mix (6, 12, 18 months)
FX_MIX = {"L1": (0.62, 0.05, 0.33), "L2": (0.05, 0.66, 0.29), "L3": (0.06, 0.08, 0.86),
          "L4": (0.52, 0.08, 0.40), "L5": (0.30, 0.30, 0.40), "L6": (0.05, 0.58, 0.37)}
TENOR_MIX = {"L1": (0.20, 0.40, 0.40), "L2": (0.50, 0.40, 0.10), "L3": (0.40, 0.40, 0.20),
             "L4": (0.10, 0.30, 0.60), "L5": (0.30, 0.40, 0.30), "L6": (0.60, 0.30, 0.10)}
DIV_MIX = {
    "L1": {"B": 0.40, "C": 0.15, "E": 0.15, "F": 0.15, "I": 0.15},
    "L2": {"F": 0.50, "G": 0.15, "I": 0.20, "C": 0.15},
    "L3": {"M": 0.65, "F": 0.10, "G": 0.10, "E": 0.15},
    "L4": {"A": 0.45, "C": 0.30, "F": 0.15, "I": 0.10},
    "L5": {"C": 0.60, "F": 0.20, "E": 0.10, "I": 0.10},
    "L6": {"G": 0.40, "F": 0.40, "I": 0.10, "C": 0.10},
}
STOP_TRADING_MONTH = (2026, 9)          # last month the seller wrote forwards

# ---------------------------------------------------------------- Step 2 truth (collateral)
PTYPE_MIX = {"L1": (0.70, 0.05, 0.05, 0.20), "L2": (0.72, 0.03, 0.10, 0.15), "L3": (0.08, 0.70, 0.07, 0.15),
             "L4": (0.60, 0.02, 0.08, 0.30), "L5": (0.55, 0.10, 0.10, 0.25), "L6": (0.15, 0.03, 0.57, 0.25)}
W_ANCHOR = 0.40         # weight a revaluation puts on the property's value at the date it is made
PHI = 0.84              # forced-sale price over true value at the sale date
DEPREC = 0.025          # value lost to ageing per year, not carried by the constant-quality index
IDIO_SD = 0.05           # property-specific log value drift per sqrt(year) around the index
VAL_SD = 0.015           # valuer noise on the fresh component of a revaluation
COST_PCT = 0.035
COST_FIXED = 15000.0
# quarterly index growth by phase (type-specific) and state offsets
Q0 = (2004, 1)
QEND_HIST = (2027, 1)
QEND_PROJ = (2029, 2)
STATE_ADJ = {"NSW": 0.0005, "VIC": -0.0010, "QLD": 0.0008, "WA": 0.0003, "SA": -0.0003}
PROJ_GROWTH = {"IND": 0.0050, "OFF": -0.0120, "RET": -0.0050, "MXD": -0.0020}

# ---------------------------------------------------------------- Step 3 truth (feed and drawdown)
CONN_SHARE = {"L1": 0.22, "L2": 0.62, "L3": 0.85, "L4": 0.12, "L5": 0.30, "L6": 0.66}
PLATFORMS = ("TALLYO", "LEDGR", "BOOKSONE")
PLATFORM_MIX = (0.50, 0.30, 0.20)
CONSUMERS = ("LIMIT_REVIEW_ENGINE", "COVENANT_WATCH", "COLLECTIONS_EIQ")
LAUNCH = (2018, 7)
OUTAGE = ((2022, 2), (2023, 3))         # Tallyo token migration: inclusive months with no delivery to any reader
PILOT = ((2024, 3), (2025, 1))          # alerts withheld from the collections queue for the pilot arm
CCF_BASE = 0.52
CCF_DIGITAL = 0.15                      # firms that adopt the feed draw their lines harder, feed or not
CCF_DIV = {"A": 0.03, "B": 0.04, "C": 0.00, "E": 0.05, "F": 0.02, "G": 0.03, "I": 0.00, "M": -0.04}
DELTA_LIMIT = 0.45                      # drawdown curbed by the limit engine and covenant watch reading the feed
DELTA_COLL = 0.05                       # drawdown curbed by the collections queue reading the feed
CCF_SD = 0.10
WINDOW = 6                              # months before default the feed acts over

N_PER_LOT = 3000
ATTRITION = 0.09


def mi(y, m):
    """Month index from Jan 2000."""
    return (y - 2000) * 12 + (m - 1)


def qi(y, q):
    return (y - 2000) * 4 + (q - 1)


def fy_of_month(m_idx):
    y = 2000 + m_idx // 12
    mo = m_idx % 12 + 1
    return y + 1 if mo >= 7 else y


def fy_months(fy):
    return mi(fy - 1, 7), mi(fy, 6)


# ---------------------------------------------------------------- CRE index
def build_index(rng):
    q_lo, q_hi = qi(*Q0), qi(*QEND_PROJ)
    nq = q_hi - q_lo + 1
    idx = {}
    for t in PTYPES:
        for s in STATES:
            g = np.zeros(nq)
            for k in range(nq):
                q = q_lo + k
                y = 2000 + q // 4
                if q < qi(2008, 1):
                    base = 0.015
                elif q < qi(2010, 1):
                    base = -0.015
                elif q < qi(2022, 3):
                    base = {"IND": 0.018, "OFF": 0.009, "RET": 0.007, "MXD": 0.011}[t]
                elif q <= qi(*QEND_HIST):
                    base = {"IND": -0.002, "OFF": -0.021, "RET": -0.010, "MXD": -0.008}[t]
                else:
                    base = PROJ_GROWTH[t]
                noise = rng.normal(0, 0.005) if q <= qi(*QEND_HIST) else 0.0
                g[k] = base + STATE_ADJ[s] + noise
            lvl = np.round(100.0 * np.exp(np.concatenate([[0.0], np.cumsum(g[1:])])), 2)   # published to 2 dp
            idx[(t, s)] = lvl
    return {"q0": q_lo, "nq": nq, "levels": idx}


def index_at(index, ptype, state, m_idx):
    """Index level at a month (linear between quarter midpoints)."""
    lv = index["levels"][(ptype, state)]
    qf = (m_idx / 3.0) - index["q0"] - 1.0 / 3.0
    qf = np.clip(qf, 0, index["nq"] - 1)
    lo = np.floor(qf).astype(int)
    hi = np.minimum(lo + 1, index["nq"] - 1)
    fr = qf - lo
    return lv[lo] * (1 - fr) + lv[hi] * fr


def index_at_vec(index, ptypes, states, m_idx):
    out = np.empty(len(ptypes))
    for t in PTYPES:
        for s in STATES:
            sel = (ptypes == t) & (states == s)
            if sel.any():
                out[sel] = index_at(index, t, s, m_idx[sel] if np.ndim(m_idx) else m_idx)
    return out


# ---------------------------------------------------------------- the world
def simulate_world(seed=SEED):
    rng = np.random.default_rng(seed)
    r_idx = np.random.default_rng(seed + 101)
    r_fx = np.random.default_rng(seed + 202)
    r_col = np.random.default_rng(seed + 303)
    r_feed = np.random.default_rng(seed + 404)
    index = build_index(r_idx)

    # year shocks (common, unexplained) for FY2014..FY2027
    year_shock = {fy: rng.normal(0, YEAR_SD) for fy in range(2014, 2028)}

    # borrowers: initial stock in FY2014 plus entrants each year
    B = {k: [] for k in ("bid", "lot", "div", "lrev", "fxtype", "x", "kshare", "h", "tenor", "orig_m",
                         "ptype", "state", "limit", "util", "ever_conn", "conn_m", "platform", "pilot_arm",
                         "vt", "v0", "depr0")}
    nid = [100000]

    def new_borrowers(lot, n, orig_lo, orig_hi):
        for _ in range(n):
            nid[0] += int(rng.integers(1, 4))
            B["bid"].append(nid[0])
            B["lot"].append(lot)
            dv = list(DIV_MIX[lot].keys())
            B["div"].append(dv[rng.choice(len(dv), p=np.array(list(DIV_MIX[lot].values())))])
            B["lrev"].append(rng.normal(15.6, 0.8))
            ft = rng.choice(3, p=FX_MIX[lot])
            B["fxtype"].append(int(ft))
            mag = rng.beta(2.5, 4.0) * 0.8
            if ft == 0:
                x = mag
            elif ft == 1:
                x = -mag
            else:
                x = rng.normal(0, 0.012)
            B["x"].append(x)
            B["kshare"].append(rng.uniform(0.0, 0.55) if ft < 2 else 0.0)
            B["h"].append(rng.uniform(0.45, 0.75) if abs(x) >= 0.08 else 0.0)
            B["tenor"].append(int((6, 12, 18)[rng.choice(3, p=TENOR_MIX[lot])]))
            om = int(rng.integers(orig_lo, orig_hi + 1))
            B["orig_m"].append(om)
            B["ptype"].append(PTYPES[rng.choice(4, p=PTYPE_MIX[lot])])
            st = LOT_STATE[lot] if rng.random() < 0.85 else STATES[int(rng.integers(0, 5))]
            if lot == "L5" and rng.random() < 0.35:
                st = "NSW"
            B["state"].append(st)
            lim = float(np.exp(rng.normal(12.6, 0.55)))
            B["limit"].append(round(lim / 5000.0) * 5000.0)
            B["util"].append(rng.beta(1.6, 4.4))
            conn = rng.random() < CONN_SHARE[lot]
            B["ever_conn"].append(bool(conn))
            # connect month: launch onward, earlier for older relationships
            cm = int(rng.integers(mi(*LAUNCH), mi(2026, 12) + 1)) if conn else -1
            cm = max(cm, om) if conn else -1
            B["conn_m"].append(cm)
            B["platform"].append(PLATFORMS[rng.choice(3, p=PLATFORM_MIX)] if conn else "")
            B["pilot_arm"].append("")
            lim_now = B["limit"][-1]
            ltv = rng.uniform(0.62, 0.92)
            B["v0"].append(lim_now / ltv)
            B["vt"].append(12 if lim_now > 450000 else (24 if lim_now > 220000 else 36))
            B["depr0"].append(0.0)

    for lot in LOTS:
        new_borrowers(lot, N_PER_LOT, mi(2003, 7), mi(2013, 6))
    alive = [True] * len(B["bid"])
    exit_m = [None] * len(B["bid"])
    default_m = [None] * len(B["bid"])

    panel = []      # (row dict)
    flows = []      # (bid, fy, receipts_aud, payments_aud)
    for fy in range(2014, 2028):
        if fy > 2014:
            for lot in LOTS:
                n_alive = sum(1 for i in range(len(alive)) if alive[i] and B["lot"][i] == lot)
                n_new = max(0, int(round(N_PER_LOT * 1.0 - n_alive + rng.normal(0, 25))))
                lo, hi = fy_months(fy)
                # the data room is drawn at 31 March 2027: FY2027 entrants are those booked by the extract
                new_borrowers(lot, n_new, lo, min(hi, mi(2027, 3)))
                alive.extend([True] * n_new)
                exit_m.extend([None] * n_new)
                default_m.extend([None] * n_new)
        lo, hi = fy_months(fy)
        frac = 1.0 if fy <= 2026 else 9.0 / 12.0          # FY2027 runs to the extract (31 March 2027)
        d = dtwi(fy)
        for i in range(len(alive)):
            if not alive[i] or B["orig_m"][i] > hi:
                continue
            x_it = B["x"][i] * float(np.exp(r_fx.normal(0, 0.10)))
            h_it = float(np.clip(B["h"][i] + r_fx.normal(0, 0.04), 0, 0.9)) if B["h"][i] > 0 else 0.0
            e_it = x_it * (1 - h_it)
            lr = B["lrev"][i] + r_fx.normal(0, 0.05)
            eta = (A0 + A_LOT[B["lot"][i]] + A_DIV[B["div"][i]] + B_SIZE * (lr - 15.6)
                   + B_GDP * (GDP[fy] - 2.5) + B_RATE * CASH_CHG[fy] + GAMMA * e_it * d + year_shock[fy])
            p = 1.0 / (1.0 + math.exp(-eta))
            p_eff = 1 - (1 - p) ** frac
            dflt = rng.random() < p_eff
            rev = float(np.exp(lr))
            k = B["kshare"][i]
            if B["fxtype"][i] < 2:
                net = abs(x_it) * rev
                big = net / (1 - k)
                small = big * k
                rec, pay = (big, small) if x_it > 0 else (small, big)
            else:
                rec = abs(x_it) * rev if x_it > 0 else 0.0
                pay = abs(x_it) * rev if x_it < 0 else 0.0
            if fy <= 2026:
                if rec + pay > 100000:              # statistics kept above AUD 100,000 a year
                    flows.append((B["bid"][i], fy, rec, pay))
                rev_rec = round(rev, -3)                     # the review records revenue to the nearest thousand
                dm = None
                lo_i = max(lo, int(B["orig_m"][i]) + 1)
                if dflt:
                    dm = int(rng.integers(lo_i, max(hi, lo_i) + 1))
                panel.append({"i": i, "fy": fy, "lrev": math.log(rev_rec), "rev": rev_rec, "h": round(h_it, 3), "e": e_it, "x": x_it, "default": int(dflt),
                              "default_m": dm, "p": p})
            else:
                if rec + pay > 100000:              # statistics kept above AUD 100,000 a year
                    flows.append((B["bid"][i], fy, rec * frac, pay * frac))
                lo_i = max(lo, int(B["orig_m"][i]) + 1)
                dm = int(rng.integers(lo_i, max(mi(2027, 3), lo_i) + 1)) if dflt else None
                if dm is not None:
                    dm = min(dm, mi(2027, 3))           # no default is recorded after the extract
            if dflt:
                alive[i] = False
                default_m[i] = dm
                exit_m[i] = default_m[i]
            elif rng.random() < ATTRITION * frac:
                alive[i] = False
                lo_i = max(lo, int(B["orig_m"][i]) + 1)
                exit_m[i] = min(int(rng.integers(lo_i, max(min(hi, mi(2027, 3)), lo_i) + 1)), mi(2027, 3))

    # trade settlement statistics: each borrower-year settled in one or two currencies per direction, in cents
    r_rec = np.random.default_rng(seed + 505)
    flow_rows = []
    agg = []
    for bid, f, rec, pay in flows:
        cents = {"RECEIPT": 0, "PAYMENT": 0}
        for direction, amt in (("RECEIPT", rec), ("PAYMENT", pay)):
            if amt <= 0:
                continue
            c_tot = int(round(amt * 100))
            alt = ("CNY", "EUR", "JPY", "NZD")[int(r_rec.integers(0, 4))]
            if r_rec.random() < 0.45 and c_tot > 200000:
                c_usd = int(round(c_tot * r_rec.uniform(0.55, 0.9)))
                parts = (("USD", c_usd), (alt, c_tot - c_usd))
            else:
                parts = (("USD" if r_rec.random() < 0.8 else alt, c_tot),)
            for ccy, c in parts:
                flow_rows.append((int(bid), int(f), ccy, direction, c))
                cents[direction] += c
        agg.append((bid, f, cents["RECEIPT"] / 100.0, cents["PAYMENT"] / 100.0))
    flows = agg

    nb = len(B["bid"])
    arr = {k: np.array(v) for k, v in B.items()}
    arr["pilot_arm"] = np.array(B["pilot_arm"], dtype="<U8")
    arr["platform"] = np.array(B["platform"], dtype="<U8")
    arr["alive"] = np.array(alive)
    arr["exit_m"] = np.array([e if e is not None else -1 for e in exit_m])
    arr["default_m"] = np.array([e if e is not None else -1 for e in default_m])
    EXTRACT = mi(2027, 3)

    # ------------------------------------------------ forward register at extract (current FX-active book)
    reg = []
    stop = mi(*STOP_TRADING_MONTH)
    cur = np.where(arr["alive"])[0]
    last_x = {}
    for row in panel:
        if row["fy"] == 2026:
            last_x[row["i"]] = (row["x"], row["lrev"])
    for i in cur:
        if arr["h"][i] <= 0:
            continue
        xl, lr = last_x.get(i, (arr["x"][i], arr["lrev"][i]))
        q_net = abs(xl) * math.exp(lr) / 4.0
        covered_to = stop + arr["tenor"][i]           # last month covered
        # quarters from Apr 2027 onward that the layered programme still covers
        q = qi(2027, 2)
        while True:
            q_start = q * 3
            if q_start > covered_to:
                break
            q_end = q_start + 2
            months_cov = min(q_end, covered_to) - q_start + 1
            notional = round(arr["h"][i] * q_net * months_cov / 3.0 * float(np.exp(r_fx.normal(0, 0.03))), 2)
            trade_m = max(q_end - arr["tenor"][i], mi(2025, 1))
            reg.append((int(arr["bid"][i]), "SELL_USD" if xl > 0 else "BUY_USD", trade_m,
                        min(q_end, covered_to), notional))
            q += 1

    # ------------------------------------------------ collateral valuations (every borrower ever on book)
    vals = []           # (bid, m, value, kind)
    true_v = {}
    depr_lag = {}
    for i in range(nb):
        om = int(arr["orig_m"][i])
        end_m = int(arr["default_m"][i]) if arr["default_m"][i] >= 0 else (
            int(arr["exit_m"][i]) if arr["exit_m"][i] >= 0 else EXTRACT)
        t, s = arr["ptype"][i], arr["state"][i]
        i0 = index_at(index, t, s, om)
        v0 = float(arr["v0"][i])
        # idiosyncratic log random walk, monthly
        A_prev = round(v0 * math.exp(r_col.normal(0, 0.04)), -3)       # valuers report to the nearest thousand
        vals.append((int(arr["bid"][i]), om, A_prev, "ORIGINATION"))
        vt = int(arr["vt"][i])
        m = om + vt + int(r_col.integers(-2, 3))
        idio = 0.0
        last_m = om
        while m <= end_m:
            idio += r_col.normal(0, IDIO_SD * math.sqrt((m - last_m) / 12.0))
            last_m = m
            age = (m - om) / 12.0
            V = v0 * index_at(index, t, s, m) / i0 * math.exp(idio - DEPREC * age)
            A = round(W_ANCHOR * V * math.exp(r_col.normal(0, VAL_SD)) + (1 - W_ANCHOR) * A_prev, -3)
            vals.append((int(arr["bid"][i]), m, A, "REVALUATION"))
            A_prev = A
            m = m + vt + int(r_col.integers(-2, 3))
        true_v[i] = (idio, last_m)

    def true_value(i, m):
        om = int(arr["orig_m"][i])
        t, s = arr["ptype"][i], arr["state"][i]
        idio, last_m = true_v[i]
        extra = r_col.normal(0, IDIO_SD * math.sqrt(max(m - last_m, 0) / 12.0))
        return float(arr["v0"][i]) * index_at(index, t, s, m) / index_at(index, t, s, om) * math.exp(
            idio + extra - DEPREC * (m - om) / 12.0)

    # realisations for defaulted borrowers
    real = []           # (bid, default_m, sale_m or -1, gross, costs, status)
    for i in np.where(arr["default_m"] >= 0)[0]:
        dm = int(arr["default_m"][i])
        sm = dm + int(r_col.integers(5, 21))
        if sm > EXTRACT:
            real.append((int(arr["bid"][i]), dm, -1, float("nan"), float("nan"), "PENDING_SALE"))
            continue
        S = round(PHI * true_value(i, sm) * math.exp(r_col.normal(0, 0.06)), -2)
        real.append((int(arr["bid"][i]), dm, sm, S, round(COST_PCT * S + COST_FIXED, 2), "SOLD"))

    # truth FY28 collateral value for current book at each FY28-default sale month (Jul 2028..Jun 2029)
    sale_months = list(range(mi(2028, 7), mi(2029, 6) + 1))
    v_sale_true = {}
    for i in cur:
        om = int(arr["orig_m"][i])
        t, s = arr["ptype"][i], arr["state"][i]
        idio, last_m = true_v[i]
        i0 = index_at(index, t, s, om)
        vv = [float(arr["v0"][i]) * index_at(index, t, s, sm) / i0 * math.exp(idio - DEPREC * (sm - om) / 12.0)
              for sm in sale_months]
        v_sale_true[i] = float(np.mean(vv))

    # ------------------------------------------------ feed: pilot arm, drawn balances, defaulted facilities
    pilot_start, pilot_end = mi(*PILOT[0]), mi(*PILOT[1])
    out_s, out_e = mi(*OUTAGE[0]), mi(*OUTAGE[1])
    for i in range(nb):
        cm = arr["conn_m"][i]
        if cm >= 0 and cm <= pilot_start:
            ended = arr["exit_m"][i]
            if ended < 0 or ended >= pilot_start:
                arr["pilot_arm"][i] = "WITHHELD" if r_feed.random() < 0.5 else "CONTROL"

    def feed_shares(i, dm):
        """Share of the WINDOW months before default with feed delivered to the limit engine (and covenant
        watch), and to the collections queue."""
        cm = arr["conn_m"][i]
        fl = fc = 0.0
        for m in range(dm - WINDOW, dm):
            if cm < 0 or m < cm:
                continue
            if arr["platform"][i] == "TALLYO" and out_s <= m <= out_e:
                continue
            fl += 1
            if arr["pilot_arm"][i] == "WITHHELD" and pilot_start <= m <= pilot_end:
                continue
            fc += 1
        return fl / WINDOW, fc / WINDOW

    def ccf_mean(i, fl, fc, dm):
        conn_now = 0 <= arr["conn_m"][i] <= dm
        c = CCF_BASE + CCF_DIGITAL * float(conn_now) + CCF_DIV[arr["div"][i]]
        return c - DELTA_LIMIT * fl - DELTA_COLL * fc

    dfac = []           # defaulted revolving facilities
    for i in np.where(arr["default_m"] >= 0)[0]:
        dm = int(arr["default_m"][i])
        if dm < mi(2015, 7):
            continue
        L = float(arr["limit"][i])
        u12 = float(np.clip(r_feed.beta(1.6, 4.4), 0.02, 0.98))
        d12 = round(u12 * L, 2)
        fl, fc = feed_shares(i, dm)
        ccf = float(np.clip(ccf_mean(i, fl, fc, dm) + r_feed.normal(0, CCF_SD), 0.0, 1.0))
        dd = d12 + ccf * (L - d12)
        dfac.append({"i": int(i), "bid": int(arr["bid"][i]), "default_m": dm, "limit": L, "drawn_12m": d12,
                     "drawn_def": round(dd, 2), "ccf": ccf, "fl": fl, "fc": fc})

    # current book drawn balance at cut-off
    drawn_now = {int(i): round(float(arr["util"][i]) * float(arr["limit"][i]), 2) for i in cur}
    # cut-off tape: latest reported annual revenue (FY2026 review, or the onboarding figure for FY2027 entrants)
    rev26 = {row["i"]: row["rev"] for row in panel if row["fy"] == 2026}
    tape_rev = {int(i): float(rev26.get(int(i), round(math.exp(float(arr["lrev"][i])), -3))) for i in cur}

    # delivery log (daily, platform x consumer): deliveries scale with connected base; outage and pilot visible
    conn_base = {}
    logrows = []
    for p in PLATFORMS:
        sel = np.where(arr["platform"] == p)[0]
        cms = arr["conn_m"][sel]
        exm = arr["exit_m"][sel]
        for m in range(mi(*LAUNCH), EXTRACT + 1):
            n_conn = int(np.sum((cms <= m) & ((exm < 0) | (exm >= m))))
            n_with = int(np.sum((cms <= m) & ((exm < 0) | (exm >= m)) & (arr["pilot_arm"][sel] == "WITHHELD")))
            conn_base[(p, m)] = n_conn
            for c in CONSUMERS:
                if p == "TALLYO" and out_s <= m <= out_e:
                    n = 0
                elif c == "COLLECTIONS_EIQ" and pilot_start <= m <= pilot_end:
                    n = n_conn - n_with
                else:
                    n = n_conn
                logrows.append((p, m, c, n))

    return {
        "seed": seed, "index": index, "B": arr, "panel": panel, "flows": flows, "register": reg,
        "valuations": vals, "realisations": real, "dfac": dfac, "drawn_now": drawn_now, "current": cur,
        "v_sale_true": v_sale_true, "year_shock": year_shock, "feed_log": logrows, "extract_m": EXTRACT,
        "sale_months": sale_months, "flow_rows": flow_rows, "tape_rev": tape_rev,
    }


if __name__ == "__main__":
    import time
    t0 = time.time()
    w = simulate_world()
    print("borrowers", len(w["B"]["bid"]), "current", len(w["current"]), "panel", len(w["panel"]),
          "flows", len(w["flows"]), "register", len(w["register"]), "valuations", len(w["valuations"]),
          "realisations", len(w["realisations"]), "dfac", len(w["dfac"]), "feedlog", len(w["feed_log"]),
          "secs", round(time.time() - t0, 1))
    pd_ = np.mean([r["default"] for r in w["panel"]])
    print("panel default rate", round(pd_, 4))
