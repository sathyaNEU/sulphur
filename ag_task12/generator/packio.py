#!/usr/bin/env python3
"""Reads the shipped data room (target/) back into the record dict the estimators take, applying the term sheet's
record scoping: voided, superseded, withdrawn, cancelled and reversed rows out, a repeated record id counted once,
"AUD" prefixes and separators stripped, ISO and dd/mm/yyyy dates both read. No latent state is read (there is none in
the pack), so the estimators' truth blocks are skipped on this dict."""
import csv
import math
import os

import numpy as np

import sim

PTYPE_CODE = {"Industrial": "IND", "Office": "OFF", "Retail": "RET", "Mixed use": "MXD"}
PLATFORM_CODE = {"Tallyo": "TALLYO", "Ledgr": "LEDGR", "BooksOne": "BOOKSONE"}
KEEP = {"FINAL", "SETTLED", "OUTSTANDING", "SOLD", "PENDING_SALE", "ACTIVE", "ENDED", "PERFORMING"}


def rows(path, id_col=0):
    seen = set()
    with open(path, newline="", encoding="utf-8") as fh:
        rd = csv.reader(fh)
        header = next(rd)
        out = []
        for r in rd:
            if id_col is not None:
                if r[id_col] in seen:
                    continue
                seen.add(r[id_col])
            out.append(r)
    return header, out


STATUS_COL = {"credit_review_panel_fy2014_fy2026.csv": 10, "trade_settlement_statistics_fy2014_fy2027.csv": 7,
              "forward_contract_register_20270331.csv": 6, "collateral_valuation_history.csv": 7,
              "workout_realisations.csv": 7, "ledgerlink_consent_register.csv": 5,
              "defaulted_revolving_facilities.csv": 8, "cutoff_loan_tape_20270331.csv": 10}


def counts(target):
    """Raw rows, repeated record ids, rows out on status, and rows kept, per scoped file."""
    out = {}
    for f, sc in STATUS_COL.items():
        with open(os.path.join(target, f), newline="", encoding="utf-8") as fh:
            rd = csv.reader(fh)
            next(rd)
            raw = list(rd)
        seen, dup, void, kept = set(), 0, 0, 0
        for r in raw:
            if r[0] in seen:
                dup += 1
                continue
            seen.add(r[0])
            if r[sc].strip() in KEEP:
                kept += 1
            else:
                void += 1
        out[f] = {"raw": len(raw), "repeated_ids": dup, "status_excluded": void, "kept": kept}
    return out


def amt(s):
    s = s.strip().replace("AUD", "").replace(",", "").strip()
    return float(s) if s else float("nan")


def month(s):
    s = s.strip()
    if not s:
        return -1
    if "/" in s:
        d, m, y = s.split("/")
    else:
        y, m, d = s.split("-")
    return sim.mi(int(y), int(m))


def bid_int(s):
    return int(s.strip()[2:])


def load(target):
    P = lambda f: os.path.join(target, f)  # noqa: E731
    reg_b = {}

    def b(bid):
        if bid not in reg_b:
            reg_b[bid] = {"lot": "", "div": "", "limit": np.nan, "ptype": "", "state": "", "conn_m": -1,
                          "platform": "", "pilot_arm": ""}
        return reg_b[bid]

    # credit review panel
    h, R = rows(P("credit_review_panel_fy2014_fy2026.csv"))
    panel_raw = []
    for r in R:
        if r[10].strip() != "FINAL":
            continue
        bid = bid_int(r[1])
        e = b(bid)
        e["lot"] = "L" + r[2].strip()[3:]
        e["div"] = r[3].strip()
        rev = amt(r[6])
        panel_raw.append((bid, int(r[4][2:]), rev, float(r[7]), int(r[8])))

    # cut-off tape
    h, R = rows(P("cutoff_loan_tape_20270331.csv"))
    tape = []
    for r in R:
        bid = bid_int(r[1])
        e = b(bid)
        e["lot"] = "L" + r[2].strip()[3:]
        e["div"] = r[3].strip()
        e["state"] = r[4].strip()
        e["ptype"] = PTYPE_CODE[r[5].strip()]
        e["limit"] = amt(r[6])
        tape.append((bid, amt(r[7]), amt(r[8])))

    # collateral valuations
    h, R = rows(P("collateral_valuation_history.csv"))
    vals = []
    for r in R:
        if r[7].strip() != "FINAL":
            continue
        bid = bid_int(r[1])
        e = b(bid)
        e["ptype"] = PTYPE_CODE[r[2].strip()]
        e["state"] = r[3].strip()
        vals.append((bid, month(r[4]), amt(r[6]), r[5].strip()))

    # workout realisations
    h, R = rows(P("workout_realisations.csv"))
    real = []
    for r in R:
        st = r[7].strip()
        if st not in KEEP:
            continue
        bid = bid_int(r[1])
        e = b(bid)
        e["limit"] = amt(r[3])
        if st == "SOLD":
            real.append((bid, month(r[2]), month(r[4]), amt(r[5]), amt(r[6]), "SOLD"))
        else:
            real.append((bid, month(r[2]), -1, float("nan"), float("nan"), st))

    # defaulted revolving facilities
    h, R = rows(P("defaulted_revolving_facilities.csv"))
    dfac_raw = []
    for r in R:
        if r[8].strip() != "FINAL":
            continue
        bid = bid_int(r[1])
        e = b(bid)
        e["lot"] = "L" + r[2].strip()[3:]
        e["div"] = r[3].strip()
        e["limit"] = amt(r[5])
        dfac_raw.append((bid, month(r[4]), amt(r[5]), amt(r[6]), amt(r[7])))

    # LedgerLink consents and the 2024 pilot
    h, R = rows(P("ledgerlink_consent_register.csv"))
    for r in R:
        e = b(bid_int(r[1]))
        e["platform"] = PLATFORM_CODE[r[2].strip()]
        e["conn_m"] = month(r[3])
    h, R = rows(P("collections_alert_pilot_2024_assignment.csv"), id_col=None)
    for r in R:
        b(bid_int(r[0]))["pilot_arm"] = r[1].strip()

    # trade settlements, re-aggregated per borrower-year
    h, R = rows(P("trade_settlement_statistics_fy2014_fy2027.csv"))
    cents = {}
    for r in R:
        if r[7].strip() != "SETTLED":
            continue
        key = (bid_int(r[1]), int(r[2][2:]))
        c = cents.setdefault(key, [0, 0])
        c[0 if r[5].strip() == "RECEIPT" else 1] += int(round(amt(r[6]) * 100))
    flows = [(k[0], k[1], c[0] / 100.0, c[1] / 100.0) for k, c in cents.items()]

    # forward register
    h, R = rows(P("forward_contract_register_20270331.csv"))
    reg = []
    for r in R:
        if r[6].strip() != "OUTSTANDING":
            continue
        reg.append((bid_int(r[1]), r[4].strip(), month(r[2]), month(r[3]), amt(r[5])))

    # CRE index, history and projection
    levels = {}
    for f in ("cre_capital_value_index_quarterly.csv", "cre_index_projection_2027q2_2029q2.csv"):
        h, R = rows(P(f), id_col=None)
        for r in R:
            y, q = int(r[0][:4]), int(r[0][5])
            levels.setdefault((PTYPE_CODE[r[1]], r[2]), {})[sim.qi(y, q)] = float(r[3])
    q0 = min(min(v) for v in levels.values())
    q1 = max(max(v) for v in levels.values())
    index = {"q0": q0, "nq": q1 - q0 + 1,
             "levels": {k: np.array([v[q] for q in range(q0, q1 + 1)]) for k, v in levels.items()}}

    # borrower arrays
    order = list(reg_b.keys())
    pos = {bid: k for k, bid in enumerate(order)}
    B = {"bid": np.array(order)}
    for f in ("lot", "div", "ptype", "state", "platform", "pilot_arm"):
        B[f] = np.array([reg_b[x][f] for x in order], dtype="<U8")
    B["limit"] = np.array([reg_b[x]["limit"] for x in order], dtype=float)
    B["conn_m"] = np.array([reg_b[x]["conn_m"] for x in order], dtype=int)

    panel = [{"i": pos[bid], "fy": fy, "lrev": math.log(rev), "rev": rev, "h": hh, "default": dflt}
             for bid, fy, rev, hh, dflt in panel_raw]
    dfac = [{"i": pos[bid], "bid": bid, "default_m": dm, "limit": L, "drawn_12m": d12, "drawn_def": dd}
            for bid, dm, L, d12, dd in dfac_raw]
    current = np.array([pos[bid] for bid, _, _ in tape])
    drawn_now = {pos[bid]: d for bid, d, _ in tape}
    tape_rev = {pos[bid]: rv for bid, _, rv in tape}
    return {"index": index, "B": B, "panel": panel, "flows": flows, "register": reg, "valuations": vals,
            "realisations": real, "dfac": dfac, "drawn_now": drawn_now, "current": current, "tape_rev": tape_rev,
            "sale_months": list(range(sim.mi(2028, 7), sim.mi(2029, 6) + 1)), "extract_m": sim.mi(2027, 3)}
