"""Reads the cut pack (target/) into the structures core.py's estimators take, the way an analyst reads the exports:

  panel(target)    per book, the December snapshots 2016 to 2026 as {year, n, nd, cd, cn}: superseded rows dropped,
                   the snapshot dated 4 January 2021 read as December 2020's; the 2026 snapshot's 16 pattern
                   counts carried in cn (no outcome yet)
  tape(target)     the collateral tape as core.py's L: property kind, the quarter of the last full appraisal (dates
                   day/month/year before the 2019 system change, ISO after), the appraised value and the balance
  indices(target)  core.py's V from the published levels: log of each level, the latest release of each period, the
                   farmland pair quarterly from 2012 (semiannual before, left out)
  record(target)   the annual default record per book 1990 to 2026 (annual rows; transfer rows are already inside them)
  register(target) the filed loss given default, the risk-rating 2027 rates and the balances; the budget's margins

Nothing here estimates anything; results.py runs core.py's estimators on what this returns.
"""
import csv
import datetime as dt
import functools
import math
import os
import sys

import numpy as np
from openpyxl import load_workbook

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import core as C  # noqa: E402
import world as WD  # noqa: E402

F = WD.FILES
CODE = {v: k for k, v in WD.BOOK_NAME.items()}
CODE[WD.OLD_VEH] = "VEH"
CODE["Personal"] = "PER"
KIND = {"Office": "office", "Retail": "retail", "Industrial": "industrial", "Farmland": "farm"}
FLAGS = ("dishonoured_payment_90d", "linked_account_over_limit", "bureau_delinquent_elsewhere", "deferral_request_90d")


def snapshot_year(s):
    d = dt.date.fromisoformat(s)
    return d.year - 1 if d.month == 1 else d.year


@functools.lru_cache(maxsize=4)
def panel(target):
    acc = {}
    with open(os.path.join(target, F["panel"]), newline="") as fh:
        rd = csv.DictReader(fh)
        for r in rd:
            if r["record_status"] != "ACTIVE":
                continue
            b, y = CODE[r["product"]], snapshot_year(r["snapshot_date"])
            j = sum(int(r[f]) << k for k, f in enumerate(FLAGS))
            cell = acc.setdefault((b, y), [np.zeros(16, np.int64), np.zeros(16, np.int64)])
            cell[0 if r["default_within_12m"] == "Y" else 1][j] += 1
    out = {}
    for b in C.PANEL:
        rows = []
        for y in C.SNAP:
            cd, cn = acc[(b, y)]
            rows.append({"year": y, "n": int(cd.sum() + cn.sum()), "nd": int(cd.sum()), "cd": cd, "cn": cn})
        out[b] = rows
    return out


def parse_date(s):
    if "/" in s:
        d, m, y = (int(x) for x in s.split("/"))
        return dt.date(y, m, d)
    return dt.date.fromisoformat(s)


def quarter_of(d):
    return (d.year - C.Q0) * 4 + (d.month - 1) // 3


@functools.lru_cache(maxsize=4)
def tape(target, use_event_date=False, mdy=False):
    """The tape as core.py's L. use_event_date and mdy are the two ways a reader can mishandle it (the last
    valuation event's date taken as the appraisal's; the old day/month/year dates read month first where they can
    be), kept for the neutrality checks."""
    acc = {"CRE": {"kind": [], "s": [], "A": [], "B": []}, "AGR": {"kind": [], "s": [], "A": [], "B": []}}
    with open(os.path.join(target, F["tape"]), newline="") as fh:
        for r in csv.DictReader(fh):
            b = CODE[r["book"]]
            raw = r["last_valuation_event_date"] if use_event_date else r["appraisal_date"]
            if mdy and "/" in raw:
                a, m, y = (int(x) for x in raw.split("/"))
                d = dt.date(y, a, m) if a <= 12 else dt.date(y, m, a)
            else:
                d = parse_date(raw)
            acc[b]["kind"].append(KIND[r["property_type"]])
            acc[b]["s"].append(quarter_of(d))
            acc[b]["A"].append(float(r["appraised_value_cad"]))
            acc[b]["B"].append(float(r["balance_cad"]))
    return {b: {"kind": np.array(v["kind"]), "s": np.array(v["s"], int), "A": np.array(v["A"]),
                "B": np.array(v["B"])} for b, v in acc.items()}


def qlabel_index(s):
    y, q = s.split("Q")
    return (int(y) - C.Q0) * 4 + int(q) - 1


@functools.lru_cache(maxsize=4)
def indices(target, first_release=False):
    """core.py's V from the two index files: log levels per quarter; the latest release of a period (the first
    when first_release, a neutrality check); NaN where a series publishes nothing."""
    V = {}
    for k in ("office", "retail", "industrial", "farm"):
        V["loc_" + k] = {"appr": np.full(C.NQ, np.nan)}
        V["nat_" + k] = {"appr": np.full(C.NQ, np.nan), "txn": np.full(C.NQ, np.nan)}
    with open(os.path.join(target, F["regional"]), newline="") as fh:
        for r in csv.DictReader(fh):
            V["loc_" + KIND[r["property_type"]]]["appr"][qlabel_index(r["quarter"])] = math.log(float(r["index_value"]))
    seen = {}
    with open(os.path.join(target, F["national"]), newline="") as fh:
        for r in csv.DictReader(fh):
            kind = "farm" if r["sector"].startswith("Farmland") else KIND[r["sector"]]
            basis = "appr" if r["basis"] == "Appraisal-based" else "txn"
            t = quarter_of(dt.date.fromisoformat(r["period_end"]))
            key = (kind, basis, t)
            rel = r["release_date"]
            if key in seen and ((rel < seen[key]) != first_release):
                continue
            seen[key] = rel
            V["nat_" + kind][basis][t] = math.log(float(r["index_value"]))
    return V


@functools.lru_cache(maxsize=4)
def record(target, with_transfers=False):
    acc = {}
    with open(os.path.join(target, F["record"]), newline="") as fh:
        for r in csv.DictReader(fh):
            b, y = CODE[r["book"]], int(r["year"])
            cell = acc.setdefault((b, y), [0, 0])
            if r["row_type"] == "Annual":
                cell[0] += int(r["loans_performing_1_jan"])
                cell[1] += int(r["defaults_in_year"])
            elif with_transfers:
                cell[0] += int(r["loans_performing_1_jan"]) * (1 if r["row_type"] == "Transfer in" else -1)
    return {b: {"n": np.array([acc[(b, y)][0] for y in C.YEARS]), "d": np.array([acc[(b, y)][1] for y in C.YEARS])}
            for b in C.BOOKS}


def _sheet_rows(ws, start=5):
    for row in ws.iter_rows(min_row=start, values_only=True):
        if row[0] is None:
            break
        yield row


@functools.lru_cache(maxsize=4)
def register(target):
    wb = load_workbook(os.path.join(target, F["params"]), read_only=True, data_only=True)
    lgd = {r[0]: r[2] / 100.0 for r in _sheet_rows(wb["Loss given default"]) if r[2] is not None}
    pd27 = {r[0]: r[2] / 100.0 for r in _sheet_rows(wb["Risk-rating 2027"])}
    bal = {r[0]: (int(r[2]), float(r[3])) for r in _sheet_rows(wb["Balances"])}
    wb2 = load_workbook(os.path.join(target, F["budget"]), read_only=True, data_only=True)
    margin = {r[0]: r[6] / 100.0 for r in _sheet_rows(wb2["Net margin 2027"])}
    return {"lgd": lgd, "pd27": pd27, "balances": bal, "margin": margin}


def budget_yield(target):
    """The budget's gross yield per book (per cent of balance), the line the net margin is built down from."""
    wb = load_workbook(os.path.join(target, F["budget"]), read_only=True, data_only=True)
    return {r[0]: r[2] / 100.0 for r in _sheet_rows(wb["Net margin 2027"])}


def tape_rates(target):
    """Each collateral book's loan interest rate on the tape, weighted by balance (per cent of balance)."""
    acc = {}
    with open(os.path.join(target, F["tape"]), newline="") as fh:
        for r in csv.DictReader(fh):
            cell = acc.setdefault(CODE[r["book"]], [0.0, 0.0])
            w = float(r["balance_cad"])
            cell[0] += w * float(r["interest_rate_pct"]) / 100.0
            cell[1] += w
    return {b: v[0] / v[1] for b, v in acc.items()}
