"""Pellbrook's systems around core.py's world: the file names, the stores' reference data, and the texture each
system adds on its own random stream (with-receipt refunds, voided and re-keyed lines, training-mode lines, post
returns and re-scanned returns at the distribution centre, the special-order system's order numbers). Nothing here
moves a line core.py draws; every estimator lives in core.py.
"""
import datetime as dt
import functools
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import core as C  # noqa: E402

ORG = "Pellbrook Retail Ltd"
PEOPLE = {"lp": "Lauren Holland", "fin": "George Hughes"}
FILES = {
    "refunds": "no_receipt_refunds_2024_2026.csv",
    "journal": "refund_till_journal_2026.csv",
    "trading": "store_trading_weekly_2024_2026.csv",
    "dc": "web_returns_received_2024_2026.csv",
    "web": "web_sales_daily_2023_2026.csv",
    "ledger": "special_order_deposits_2024_2026.csv",
    "open": "special_order_open_deposits_month_end.xlsx",
    "policy": "refund_policy_2026.pdf",
    "exceptions": "exception_list_2026.xlsx",
    "stores": "stores.csv",
    "calendar": "trading_calendar_2024_2026.csv",
    "giftcards": "gift_card_liability_2026.csv",
    "stock": "stock_count_variances_2026.csv",
}
DISTRACTORS = ["giftcards", "stock"]
AS_OF = "2027-01-08"

TOWNS = ["Bedford", "Basingstoke", "Lincoln", "Harrogate", "Chelmsford", "Worcester", "Taunton", "Shrewsbury",
         "Kettering", "Salisbury", "Loughborough", "Stafford", "Guildford", "Peterborough", "Ipswich", "Colchester",
         "Darlington", "Doncaster", "Gloucester", "Hereford", "Banbury", "Aylesbury", "Maidstone", "Tunbridge Wells",
         "Northampton", "Wakefield", "Chesterfield", "Macclesfield", "Huddersfield", "Lancaster", "Carlisle",
         "Exeter", "Yeovil", "Cheltenham", "Swindon", "Reading", "Canterbury", "Bath", "Stockport", "Warrington"]
FORMATS = ["High street", "Retail park", "Shopping centre"]
AREA = {  # Pellbrook's five trading areas
    "Bedford": "East", "Basingstoke": "South East", "Lincoln": "Midlands", "Harrogate": "North",
    "Chelmsford": "East", "Worcester": "Midlands", "Taunton": "South West", "Shrewsbury": "Midlands",
    "Kettering": "Midlands", "Salisbury": "South West", "Loughborough": "Midlands", "Stafford": "Midlands",
    "Guildford": "South East", "Peterborough": "East", "Ipswich": "East", "Colchester": "East",
    "Darlington": "North", "Doncaster": "North", "Gloucester": "South West", "Hereford": "Midlands",
    "Banbury": "South East", "Aylesbury": "South East", "Maidstone": "South East", "Tunbridge Wells": "South East",
    "Northampton": "Midlands", "Wakefield": "North", "Chesterfield": "Midlands", "Macclesfield": "North",
    "Huddersfield": "North", "Lancaster": "North", "Carlisle": "North", "Exeter": "South West",
    "Yeovil": "South West", "Cheltenham": "South West", "Swindon": "South West", "Reading": "South East",
    "Canterbury": "South East", "Bath": "South West", "Stockport": "North", "Warrington": "North",
}



@functools.lru_cache(maxsize=1)
def world():
    return C.build_world()


@functools.lru_cache(maxsize=1)
def stores():
    """Store reference data: town, format, opening year, refund tills, home studio, the three codes."""
    W = world()
    rs = np.random.default_rng([C.SEED, 31])
    towns = list(rs.permutation(TOWNS))[:len(W["stores"])]
    out = {}
    for i, s in enumerate(W["stores"]):
        n = int(s[1:])
        fmt = FORMATS[int(rs.choice(3, p=[0.45, 0.35, 0.20]))]
        out[s] = {"store": s, "pos_no": n, "branch": "PB-%d" % n, "town": str(towns[i]), "format": fmt,
                  "opened": int(rs.choice([1987, 1991, 1994, 1998, 2001, 2003, 2006, 2009, 2012, 2015, 2018])),
                  "tills": int(W["tills"][s]), "studio": s in W["ledger"]["studios"],
                  "area": AREA[str(towns[i])]}
        rs.integers(0, 5)  # kept, so the later stores' formats and years keep their draws
    return out


def ts(day_index, minute):
    """Day index from 1 January 2024 and minute of day to a timestamp to the second."""
    sec = int(round(float(minute) * 60.0))
    d = C.A0 + dt.timedelta(int(day_index))
    return dt.datetime(d.year, d.month, d.day) + dt.timedelta(seconds=sec)


@functools.lru_cache(maxsize=1)
def till_of_line():
    """core.py keys a till only at the six listed stores; the other stores' lines get theirs here."""
    W = world()
    ref = W["ref"]
    rs = np.random.default_rng([C.SEED, 41])
    till = ref["till"].copy()
    z = till == 0
    nt = np.array([W["tills"][s] for s in ref["store"][z]])
    till[z] = 1 + (rs.random(int(z.sum())) * nt).astype(int)
    return till


OPERATORS = {}


def operators(s, rs):
    if s not in OPERATORS:
        n = int(rs.integers(9, 21))
        OPERATORS[s] = ["%04d" % x for x in rs.choice(np.arange(1100, 9900), size=n, replace=False)]
    return OPERATORS[s]
