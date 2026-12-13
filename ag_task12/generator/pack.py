#!/usr/bin/env python3
"""Writes the data room CSVs for ag_task12 architecture 9 from one simulate_world() run.

Every record is the seller's own record of the simulated process; Layer 1 texture (repeated export rows, voided or
superseded rows carrying their status, mixed ISO and dd/mm/yyyy dates, "AUD" prefixes and thousands separators on some
amounts, padded status codes) is laid on with its own seeded stream and never changes a figure once the term sheet's
record scoping is applied."""
import calendar
import csv
import datetime as dt
import math
import os

import numpy as np

import sim
import world

PTYPE_LABEL = {"IND": "Industrial", "OFF": "Office", "RET": "Retail", "MXD": "Mixed use"}
PLATFORM_LABEL = {"TALLYO": "Tallyo", "LEDGR": "Ledgr", "BOOKSONE": "BooksOne"}
CONSUMER_LABEL = {"LIMIT_REVIEW_ENGINE": "LIMIT_REVIEW_ENGINE", "COVENANT_WATCH": "COVENANT_WATCH",
                  "COLLECTIONS_EIQ": "COLLECTIONS_EIQ"}
LOT_CODE = {l: "LOT%s" % l[1] for l in sim.LOTS}


def ym(m):
    return 2000 + m // 12, m % 12 + 1


def day_in_month(m, rng, lo=1, hi=None, business=True):
    y, mo = ym(m)
    nd = calendar.monthrange(y, mo)[1]
    hi = nd if hi is None else min(hi, nd)
    for _ in range(40):
        d = int(rng.integers(lo, hi + 1))
        dd = dt.date(y, mo, d)
        if not business or dd.weekday() < 5:
            return dd
    return dt.date(y, mo, lo)


def month_end(m):
    y, mo = ym(m)
    return dt.date(y, mo, calendar.monthrange(y, mo)[1])


def bid_str(b):
    return "NB%06d" % int(b)


def ids(prefix, n, rng, start=10000, width=7):
    steps = rng.integers(1, 6, size=n)
    nums = start + np.cumsum(steps)
    return ["%s%0*d" % (prefix, width, int(x)) for x in nums]


def fmt_amt(v, rng, p_prefix=0.0):
    s = "%.2f" % v
    if p_prefix and rng.random() < p_prefix:
        return "AUD {:,.2f}".format(v)
    return s


def fmt_int(v, rng, p_prefix=0.0):
    if p_prefix and rng.random() < p_prefix:
        return "AUD {:,d}".format(int(v))
    return "%d" % int(v)


def fmt_date(d, rng, p_dmy=0.0):
    if d is None:
        return ""
    if p_dmy and rng.random() < p_dmy:
        return d.strftime("%d/%m/%Y")
    return d.isoformat()


class Mess:
    """Layer 1 texture for one file: repeated export rows after their originals, voided copies carrying their own
    id and status, and padded status codes."""

    def __init__(self, key, p_dup=0.015, p_void=0.012, p_pad=0.04):
        self.rng = np.random.default_rng([world.SEED, 9001, key])
        self.p_dup, self.p_void, self.p_pad = p_dup, p_void, p_pad

    def pad(self, status):
        return status + " " if self.rng.random() < self.p_pad else status

    def apply(self, rows, void_fn=None):
        """rows: list of lists (already formatted). void_fn(row, rng) returns a voided copy or None."""
        out = []
        pending = []
        for r in rows:
            out.append(r)
            if void_fn is not None and self.rng.random() < self.p_void:
                v = void_fn(r, self.rng)
                if v is not None:
                    out.append(v)
            if self.rng.random() < self.p_dup:
                pending.append((len(out) + int(self.rng.integers(0, 4)), list(r)))
            while pending and pending[0][0] <= len(out):
                out.append(pending.pop(0)[1])
        out.extend(p[1] for p in pending)
        return out


def write_csv(path, header, rows):
    with open(path, "w", newline="", encoding="utf-8") as fh:
        wr = csv.writer(fh, lineterminator="\r\n")
        wr.writerow(header)
        wr.writerows(rows)


# --------------------------------------------------------------------------- files
def write_panel(w, out):
    B = w["B"]
    mess = Mess(1, p_dup=0.012, p_void=0.010)
    rng = mess.rng
    P = w["panel"]
    rid = ids("CRV", len(P) * 2, np.random.default_rng([world.SEED, 11]), start=4000000, width=8)
    k = [0]

    def nid():
        k[0] += 1
        return rid[k[0] - 1]

    rows = []
    for r in sorted(P, key=lambda r: (r["fy"], int(B["bid"][r["i"]]))):
        i = r["i"]
        fy = r["fy"]
        comp = day_in_month(sim.mi(fy, int(rng.integers(8, 12))), rng)
        dd = day_in_month(r["default_m"], rng, business=False) if r["default"] else None
        rows.append([nid(), bid_str(B["bid"][i]), LOT_CODE[B["lot"][i]], B["div"][i], "FY%d" % fy,
                     fmt_date(comp, rng, 0.22), fmt_int(r["rev"], rng, 0.06), "%.3f" % r["h"], str(r["default"]),
                     fmt_date(dd, rng, 0.22), mess.pad("FINAL")])

    def void(r, g):
        v = list(r)
        v[0] = nid()
        rev = float(r[6].replace("AUD ", "").replace(",", ""))
        v[6] = "%d" % int(round(rev * g.uniform(0.7, 1.3), -3))
        v[10] = "VOID_SUPERSEDED"
        return v

    rows = mess.apply(rows, void)
    write_csv(os.path.join(out, world.PANEL),
              ["review_id", "borrower_id", "sale_lot", "anzsic_division", "financial_year", "review_completed",
               "annual_revenue_aud", "fx_forward_cover_ratio", "default_in_year", "default_date", "review_status"],
              rows)
    return len(rows)


def write_settlements(w, out):
    mess = Mess(2, p_dup=0.012, p_void=0.010)
    rng = mess.rng
    fr = w["flow_rows"]
    sid = ids("TSS", len(fr) * 2, np.random.default_rng([world.SEED, 12]), start=1200000, width=8)
    k = [0]

    def nid():
        k[0] += 1
        return sid[k[0] - 1]

    rows = []
    for bid, fy, ccy, direction, c in sorted(fr, key=lambda t: (t[1], t[0], t[3], t[2])):
        pend = dt.date(2027, 3, 31) if fy == 2027 else dt.date(fy, 6, 30)
        rows.append([nid(), bid_str(bid), "FY%d" % fy, pend.isoformat(), ccy, direction,
                     fmt_amt(c / 100.0, rng, 0.05), mess.pad("SETTLED")])

    def void(r, g):
        v = list(r)
        v[0] = nid()
        amt = float(r[6].replace("AUD ", "").replace(",", ""))
        v[6] = "%.2f" % (amt * g.uniform(0.5, 1.5))
        v[7] = "VOID_REVERSED"
        return v

    rows = mess.apply(rows, void)
    write_csv(os.path.join(out, world.SETTLE),
              ["settlement_id", "borrower_id", "financial_year", "period_end", "currency", "direction",
               "settled_aud_equivalent", "record_status"], rows)
    return len(rows)


def write_forwards(w, out):
    mess = Mess(3, p_dup=0.015, p_void=0.02)
    rng = mess.rng
    reg = w["register"]
    cid = ids("FWD", len(reg) * 2, np.random.default_rng([world.SEED, 13]), start=300000, width=7)
    k = [0]

    def nid():
        k[0] += 1
        return cid[k[0] - 1]

    rows = []
    for bid, side, trade_m, mat_m, notional in sorted(reg, key=lambda t: (t[0], t[3])):
        rows.append([nid(), bid_str(bid), fmt_date(day_in_month(trade_m, rng), rng, 0.15),
                     fmt_date(day_in_month(mat_m, rng, lo=20), rng, 0.15), side,
                     fmt_amt(notional, rng, 0.05), mess.pad("OUTSTANDING")])

    def void(r, g):
        v = list(r)
        v[0] = nid()
        v[6] = "CANCELLED"
        return v

    rows = mess.apply(rows, void)
    write_csv(os.path.join(out, world.FORWARDS),
              ["contract_id", "borrower_id", "trade_date", "maturity_date", "direction", "notional_aud",
               "contract_status"], rows)
    return len(rows)


def write_valuations(w, out):
    B = w["B"]
    mess = Mess(4, p_dup=0.012, p_void=0.008)
    rng = mess.rng
    pos = {int(b): k for k, b in enumerate(B["bid"])}
    V = sorted(w["valuations"], key=lambda t: (t[1], t[0]))
    vid = ids("VAL", len(V) * 2, np.random.default_rng([world.SEED, 14]), start=2000000, width=8)
    k = [0]

    def nid():
        k[0] += 1
        return vid[k[0] - 1]

    rows = []
    for bid, m, A, kind in V:
        i = pos[bid]
        rows.append([nid(), bid_str(bid), PTYPE_LABEL[B["ptype"][i]], B["state"][i],
                     fmt_date(day_in_month(m, rng), rng, 0.22), kind, fmt_int(A, rng, 0.06), mess.pad("FINAL")])

    def void(r, g):
        v = list(r)
        v[0] = nid()
        a = float(r[6].replace("AUD ", "").replace(",", ""))
        v[6] = "%d" % int(round(a * g.uniform(0.85, 1.15), -3))
        v[7] = "VOID_WITHDRAWN"
        return v

    rows = mess.apply(rows, void)
    write_csv(os.path.join(out, world.VALUATIONS),
              ["valuation_id", "borrower_id", "property_type", "state", "valuation_date", "valuation_type",
               "assessed_value_aud", "valuation_status"], rows)
    return len(rows)


def write_realisations(w, out):
    B = w["B"]
    mess = Mess(5, p_dup=0.015, p_void=0.0)
    rng = mess.rng
    pos = {int(b): k for k, b in enumerate(B["bid"])}
    R = sorted(w["realisations"], key=lambda t: (t[1], t[0]))
    rid = ids("WRK", len(R) * 2, np.random.default_rng([world.SEED, 15]), start=50000, width=6)
    rows = []
    for k, (bid, dm, sm, S, cost, status) in enumerate(R):
        i = pos[bid]
        dd = day_in_month(dm, rng, business=False)
        if status == "SOLD":
            sd = fmt_date(day_in_month(sm, rng), rng, 0.2)
            gp, cs = fmt_amt(S, rng, 0.05), fmt_amt(cost, rng, 0.05)
        else:
            sd, gp, cs = "", "", ""
        rows.append([rid[k], bid_str(bid), fmt_date(dd, rng, 0.2), fmt_amt(float(B["limit"][i]), rng, 0.0),
                     sd, gp, cs, mess.pad(status)])
    rows = mess.apply(rows)
    write_csv(os.path.join(out, world.REALISATIONS),
              ["workout_id", "borrower_id", "default_date", "facility_limit_aud", "sale_settlement_date",
               "gross_sale_price_aud", "realisation_costs_aud", "workout_status"], rows)
    return len(rows)


def write_index(w, out):
    idx = w["index"]
    q0, nq = idx["q0"], idx["nq"]
    hist_end = sim.qi(*sim.QEND_HIST)
    hist, proj = [], []
    for k in range(nq):
        q = q0 + k
        lab = "%dQ%d" % (2000 + q // 4, q % 4 + 1)
        for t in sim.PTYPES:
            for s in sim.STATES:
                row = [lab, PTYPE_LABEL[t], s, "%.2f" % idx["levels"][(t, s)][k]]
                (hist if q <= hist_end else proj).append(row)
    write_csv(os.path.join(out, world.CRE_INDEX), ["quarter", "property_type", "state", "capital_value_index"],
              hist)
    write_csv(os.path.join(out, world.CRE_PROJ), ["quarter", "property_type", "state", "capital_value_index"],
              proj)
    return len(hist), len(proj)


def write_macro(out):
    rows = []
    for fy in range(2013, 2028):
        rows.append(["FY%d" % fy, "%.1f" % sim.GDP[fy] if fy in sim.GDP else "",
                     "%.2f" % sim.CASH_CHG[fy] if fy in sim.CASH_CHG else "", "%.1f" % sim.TWI[fy],
                     "ACTUAL" if fy <= 2026 else "ACTUAL_9M_ANNUALISED"])
    rows.append(["FY2028", "%.1f" % sim.GDP_FY28, "%.2f" % sim.CASH_CHG_FY28, "%.1f" % sim.TWI_FY28,
                 "SCHEDULE_B_ASSUMPTION"])
    write_csv(os.path.join(out, world.MACRO),
              ["financial_year", "real_gdp_growth_pct", "cash_rate_change_pp", "trade_weighted_index_avg", "basis"],
              rows)
    return len(rows)


def write_consents(w, out):
    B = w["B"]
    mess = Mess(6, p_dup=0.012, p_void=0.0)
    rng = mess.rng
    sel = np.where((B["conn_m"] >= 0) & ((B["exit_m"] < 0) | (B["conn_m"] <= B["exit_m"])))[0]
    sel = sel[np.argsort(B["conn_m"][sel], kind="stable")]
    cid = ids("LLC", len(sel), np.random.default_rng([world.SEED, 16]), start=700000, width=7)
    rows = []
    for k, i in enumerate(sel):
        ex = int(B["exit_m"][i])
        status = "ACTIVE" if ex < 0 else "ENDED"
        rows.append([cid[k], bid_str(B["bid"][i]), PLATFORM_LABEL[B["platform"][i]],
                     fmt_date(day_in_month(int(B["conn_m"][i]), rng, business=False), rng, 0.2),
                     fmt_date(day_in_month(ex, rng, business=False), rng, 0.2) if ex >= 0 else "",
                     mess.pad(status)])
    rows = mess.apply(rows)
    write_csv(os.path.join(out, world.CONSENTS),
              ["consent_id", "borrower_id", "source_platform", "consent_granted", "consent_ended",
               "consent_status"], rows)
    return len(rows)


def write_feedlog(w, out):
    rows = []
    for p, m, c, n in w["feed_log"]:
        y, mo = ym(m)
        rows.append(["%04d-%02d" % (y, mo), PLATFORM_LABEL[p], CONSUMER_LABEL[c], str(n)])
    write_csv(os.path.join(out, world.FEEDLOG),
              ["delivery_month", "source_platform", "consuming_system", "borrower_feeds_delivered"], rows)
    return len(rows)


def write_pilot(w, out):
    B = w["B"]
    rng = np.random.default_rng([world.SEED, 17])
    sel = np.where(B["pilot_arm"] != "")[0]
    sel = sel[np.argsort(B["bid"][sel], kind="stable")]
    rows = []
    for i in sel:
        rows.append([bid_str(B["bid"][i]), B["pilot_arm"][i], fmt_date(dt.date(2024, 3, 1), rng, 0.0),
                     fmt_date(dt.date(2025, 1, 31), rng, 0.0)])
    write_csv(os.path.join(out, world.PILOT),
              ["borrower_id", "pilot_arm", "arm_start", "arm_end"], rows)
    return len(rows)


def write_defaulted(w, out):
    B = w["B"]
    mess = Mess(7, p_dup=0.015, p_void=0.012)
    rng = mess.rng
    F = sorted(w["dfac"], key=lambda f: (f["default_m"], f["bid"]))
    fid = ids("RVF", len(F) * 2, np.random.default_rng([world.SEED, 18]), start=880000, width=7)
    k = [0]

    def nid():
        k[0] += 1
        return fid[k[0] - 1]

    rows = []
    for f in F:
        i = f["i"]
        rows.append([nid(), bid_str(f["bid"]), LOT_CODE[B["lot"][i]], B["div"][i],
                     fmt_date(day_in_month(f["default_m"], rng, business=False), rng, 0.2),
                     fmt_amt(f["limit"], rng, 0.04), fmt_amt(f["drawn_12m"], rng, 0.04),
                     fmt_amt(f["drawn_def"], rng, 0.04), mess.pad("FINAL")])

    def void(r, g):
        v = list(r)
        v[0] = nid()
        d = float(r[7].replace("AUD ", "").replace(",", ""))
        v[7] = "%.2f" % (d * g.uniform(0.8, 1.1))
        v[8] = "VOID_REVERSED"
        return v

    rows = mess.apply(rows, void)
    write_csv(os.path.join(out, world.DEFAULTED),
              ["facility_id", "borrower_id", "sale_lot", "anzsic_division", "default_date", "facility_limit_aud",
               "drawn_balance_12m_before_default_aud", "drawn_balance_at_default_aud", "record_status"], rows)
    return len(rows)


def write_tape(w, out):
    B = w["B"]
    mess = Mess(8, p_dup=0.006, p_void=0.0)
    rng = mess.rng
    cur = sorted(w["current"], key=lambda i: (B["lot"][i], int(B["bid"][i])))
    lid = ids("NBL", len(cur), np.random.default_rng([world.SEED, 19]), start=6100000, width=8)
    rev26 = {row["i"] for row in w["panel"] if row["fy"] == 2026}
    rows = []
    for k, i in enumerate(cur):
        i = int(i)
        rows.append([lid[k], bid_str(B["bid"][i]), LOT_CODE[B["lot"][i]], B["div"][i], B["state"][i],
                     PTYPE_LABEL[B["ptype"][i]], fmt_amt(float(B["limit"][i]), rng, 0.04),
                     fmt_amt(w["drawn_now"][i], rng, 0.04), fmt_int(w["tape_rev"][i], rng, 0.04),
                     "FY2026_REVIEW" if i in rev26 else "ONBOARDING", mess.pad("PERFORMING")])
    rows = mess.apply(rows)
    write_csv(os.path.join(out, world.TAPE),
              ["loan_id", "borrower_id", "sale_lot", "anzsic_division", "security_state", "security_property_type",
               "facility_limit_aud", "drawn_balance_aud", "latest_annual_revenue_aud", "revenue_source",
               "account_status"], rows)
    return len(rows)


def write_deposits(w, out):
    rng = np.random.default_rng([world.SEED, 21])
    rows = []
    base = {l: rng.uniform(380, 720) for l in sim.LOTS}
    for m in range(sim.mi(2019, 7), sim.mi(2027, 3) + 1):
        y, mo = ym(m)
        for l in sim.LOTS:
            base[l] *= math.exp(rng.normal(0.002, 0.018))
            n = int(rng.integers(2600, 3100))
            rows.append(["%04d-%02d" % (y, mo), LOT_CODE[l], str(n), "%.2f" % base[l],
                         "%.1f" % (base[l] * 1000.0 / n), "%.2f" % (base[l] * rng.uniform(0.28, 0.36)),
                         "%.3f" % rng.uniform(0.6, 2.4)])
    write_csv(os.path.join(out, world.DEPOSITS),
              ["month", "sale_lot", "deposit_accounts", "total_balance_aud_m", "avg_balance_aud_k",
               "term_deposits_aud_m", "avg_rate_paid_pct"], rows)
    return len(rows)


def write_complaints(w, out):
    rng = np.random.default_rng([world.SEED, 22])
    cats = ["Fees and charges", "Account servicing", "Online banking access", "Merchant terminal",
            "Credit decision", "Statement error", "Hardship request handling", "Branch service"]
    chans = ["Phone", "Email", "Relationship manager", "Online form", "AFCA referral"]
    rows = []
    cid = ids("CMP", 2400, rng, start=25000, width=6)
    d0 = dt.date(2025, 7, 1)
    for k in range(2400):
        d = d0 + dt.timedelta(days=int(rng.integers(0, 365 * 1.75)))
        stat = "CLOSED" if rng.random() < 0.93 else "OPEN"
        rows.append([cid[k], d.isoformat(), LOT_CODE[sim.LOTS[int(rng.integers(0, 6))]],
                     cats[int(rng.integers(0, len(cats)))], chans[int(rng.integers(0, len(chans)))],
                     str(int(rng.gamma(2.0, 9.0))) if stat == "CLOSED" else "", stat])
    rows.sort(key=lambda r: r[1])
    write_csv(os.path.join(out, world.COMPLAINTS),
              ["complaint_id", "received_date", "sale_lot", "category", "channel", "days_to_resolve", "status"],
              rows)
    return len(rows)


def write_all(w, out):
    os.makedirs(out, exist_ok=True)
    n = {}
    n[world.PANEL] = write_panel(w, out)
    n[world.SETTLE] = write_settlements(w, out)
    n[world.FORWARDS] = write_forwards(w, out)
    n[world.VALUATIONS] = write_valuations(w, out)
    n[world.REALISATIONS] = write_realisations(w, out)
    n[world.CRE_INDEX], n[world.CRE_PROJ] = write_index(w, out)
    n[world.MACRO] = write_macro(out)
    n[world.CONSENTS] = write_consents(w, out)
    n[world.FEEDLOG] = write_feedlog(w, out)
    n[world.PILOT] = write_pilot(w, out)
    n[world.DEFAULTED] = write_defaulted(w, out)
    n[world.TAPE] = write_tape(w, out)
    n[world.DEPOSITS] = write_deposits(w, out)
    n[world.COMPLAINTS] = write_complaints(w, out)
    return n


if __name__ == "__main__":
    import sys
    import time
    t0 = time.time()
    w = sim.simulate_world()
    out = sys.argv[1] if len(sys.argv) > 1 else "/tmp/ag12_pack"
    print(write_all(w, out), round(time.time() - t0, 1), "s")
