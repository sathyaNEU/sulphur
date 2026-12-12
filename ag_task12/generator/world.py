#!/usr/bin/env python3
"""World constants, identifiers, calendar helpers, and core.py data bridge for ag_task12 (v8)."""
import calendar
import datetime as dt
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.abspath(os.path.join(HERE, ".."))
REPO_DIR = os.path.abspath(os.path.join(TASK_DIR, ".."))

if HERE not in sys.path:
    sys.path.insert(0, HERE)

import core  # noqa: E402

SEED = core.SEED
PORTFOLIOS = core.PORTFOLIOS
PORTFOLIOS_ALPHA = tuple(sorted(PORTFOLIOS))
PORTFOLIO_LABELS = core.PORTFOLIO_LABELS
HURDLE_CAD_M = core.HURDLE_CAD_M
FIXED_ACQ_AMORT = core.FIXED_ACQ_AMORT
FY28_CORRA_PCT = core.FY28_CORRA_PCT

ORG_NAME = "Laurentian Commercial Factoring Inc."
AS_OF_DATE = "2027-05-14"
ARCHIVE_CLOSE = "2027-04-30"
PERSONAS = (
    "Matthew Tucker",
    "Justin French",
    "Laura Pineda",
    "Megan Hamilton",
    "John Zavala",
)


def month_sequence(start_year, start_month, count):
    out = []
    y, m = start_year, start_month
    for _ in range(count):
        out.append(f"{y:04d}-{m:02d}")
        m += 1
        if m > 12:
            m = 1
            y += 1
    return out


MONTHS_S1 = month_sequence(2021, 5, core.S1_N_MONTHS)   # 72 months: 2021-05 .. 2027-04
MONTHS_S2 = month_sequence(2019, 5, core.S2_T_TOTAL)    # 110 months: 2019-05 .. 2028-06
MONTHS_S2_HIST = MONTHS_S2[:core.S2_T_HIST]             # 96 months: 2019-05 .. 2027-04
MONTHS_S2_FWD = MONTHS_S2[core.S2_T_HIST:]              # 14 months: 2027-05 .. 2028-06
MONTHS_FY28 = MONTHS_S2[core.S2_T_HIST + core.S2_T_GAP:]  # 12 months: 2027-07 .. 2028-06


def quarter_sequence(start_year, start_q, count):
    out = []
    y, q = start_year, start_q
    for _ in range(count):
        out.append(f"{y:04d}Q{q}")
        q += 1
        if q > 4:
            q = 1
            y += 1
    return out


QUARTERS_S3 = quarter_sequence(2021, 1, 25)  # 25 closed quarters: 2021Q1 .. 2027Q1

DESK_IDS = [f"DESK_{i + 1:02d}" for i in range(len(core.S1_DESK_ASSIGNMENT))]
ANCHOR_IDS = [f"ANCHOR_{i + 1:02d}" for i in range(core.S2_N_ANCHORS)]

# 18 realistic Canadian diversified corporate holding entities (zero sector clues, zero human names)
ANCHOR_NAMES = [
    "Lillooet Mercantile Holdings Corp.",
    "Rideau Integrated Group Ltd.",
    "Matapedia National Enterprises Inc.",
    "Frontenac Commercial Corp.",
    "Kawartha Diversified Partners Ltd.",
    "Gatineau Consolidated Corp.",
    "Nipigon Commercial Holdings Ltd.",
    "Selkirk Canadian Group Inc.",
    "Kispiox National Enterprises Ltd.",
    "Fundy Commercial Partners Corp.",
    "Saguenay Integrated Holdings Inc.",
    "Shuswap Diversified Group Ltd.",
    "Kootenay Consolidated Partners Inc.",
    "Miramichi Commercial Holdings Ltd.",
    "Temiskaming National Group Corp.",
    "Madawaska Diversified Enterprises Inc.",
    "Chaudiere Commercial Group Ltd.",
    "Assiniboine Integrated Holdings Corp.",
]


def make_nonconstant_ids(prefix, count, start, min_step, max_step, rng, width=0):
    steps = rng.integers(min_step, max_step + 1, size=count)
    nums = start + np.cumsum(steps)
    if width > 0:
        return [f"{prefix}{int(n):0{width}d}" for n in nums]
    return [f"{prefix}{int(n)}" for n in nums]


def _build_entity_ids():
    rng = np.random.default_rng(SEED + 7703)
    sellers = make_nonconstant_ids("SLR_", 36, 100, 3, 17, rng, width=3)
    facilities = make_nonconstant_ids("FAC_", 36, 200, 4, 19, rng, width=3)
    return sellers, facilities


SELLER_IDS, FACILITY_IDS = _build_entity_ids()

FACILITIES_BY_PORTFOLIO = {
    p: FACILITY_IDS[i * 6:(i + 1) * 6]
    for i, p in enumerate(PORTFOLIOS)
}


def business_days_in_month(ym):
    y, m = int(ym[:4]), int(ym[5:7])
    _, ndays = calendar.monthrange(y, m)
    days = []
    for d in range(1, ndays + 1):
        wd = dt.date(y, m, d).weekday()
        if wd < 5:
            days.append(dt.date(y, m, d))
    return days


def quarter_settlement_dates(qstr):
    y = int(qstr[:4])
    q = int(qstr[5])
    end_month = q * 3
    if end_month == 12:
        ny, nm = y + 1, 1
    else:
        ny, nm = y, end_month + 1
    # Settled between day 7 and day 26 of the month immediately following quarter end (2027Q1 -> Apr 2027 <= 2027-04-30)
    days = []
    for d in range(7, 27):
        date_obj = dt.date(ny, nm, d)
        if date_obj.weekday() < 5:
            days.append(date_obj)
    return days


def format_date_messy(date_obj, rng, pct_canadian=0.25):
    if rng.random() < pct_canadian:
        return date_obj.strftime("%d/%m/%Y")
    return date_obj.strftime("%Y-%m-%d")


def build_corra_series(rng):
    """Realistic monthly Bank of Canada CORRA reference series (May 2019 to Apr 2027, 96 months)."""
    # Piecewise Canadian rate cycle: 2019 (~1.75%), 2020-2021 (~0.25%), 2022-2023 hike to ~5.00%, 2024-2027 easing to ~3.80%
    anchors = [
        (0, 1.75), (9, 1.74), (11, 0.28), (33, 0.24),
        (36, 1.05), (42, 3.75), (49, 4.98), (59, 5.00),
        (65, 4.25), (72, 3.55), (84, 3.65), (95, 3.82),
    ]
    xs = np.array([a[0] for a in anchors], dtype=float)
    ys = np.array([a[1] for a in anchors], dtype=float)
    base = np.interp(np.arange(core.S2_T_HIST, dtype=float), xs, ys)
    noise = rng.normal(0.0, 0.035, size=core.S2_T_HIST)
    return np.round(np.clip(base + noise, 0.15, 5.35), 2)


def build_world_data(seed=SEED):
    """Run core.py's exact deterministic child RNG streams and return (rec1, rec2, rec3, corra_96)."""
    rng1 = np.random.default_rng(seed)
    rng2 = np.random.default_rng(seed + 10007)
    rng3 = np.random.default_rng(seed + 20011)
    rng_m = np.random.default_rng(seed + 30013)
    rec1 = core.simulate_step1(rng1)
    rec2 = core.simulate_step2(rng2)
    rec3 = core.simulate_step3(rng3)
    corra_96 = build_corra_series(rng_m)
    return rec1, rec2, rec3, corra_96


# Distinct, in-fiction save stamps (UTC; all pack stamps <= 2027-05-14; even seconds for DOS ZIP precision)
TARGET_FILE_STAMPS = {
    "boc_corra_cad_yield_curve_2021_2027.csv": dt.datetime(2027, 5, 1, 15, 12, 40, tzinfo=dt.timezone.utc),
    "montreal_toronto_backoffice_staffing_2024_2027.csv": dt.datetime(2027, 5, 2, 16, 28, 14, tzinfo=dt.timezone.utc),
    "factoring_fee_ledger.csv": dt.datetime(2027, 5, 3, 13, 41, 22, tzinfo=dt.timezone.utc),
    "seller_reserve_settlements.csv": dt.datetime(2027, 5, 4, 14, 7, 50, tzinfo=dt.timezone.utc),
    "bank_lockbox_clearings.csv": dt.datetime(2027, 5, 5, 15, 53, 8, tzinfo=dt.timezone.utc),
    "portfolio_funding_carry_monthly.csv": dt.datetime(2027, 5, 6, 13, 19, 44, tzinfo=dt.timezone.utc),
    "canadian_anchor_buyer_credit_monitor.csv": dt.datetime(2027, 5, 7, 16, 4, 36, tzinfo=dt.timezone.utc),
    "obligor_loss_records.csv": dt.datetime(2027, 5, 8, 17, 22, 18, tzinfo=dt.timezone.utc),
    "fy28_portfolio_turnover_plan.csv": dt.datetime(2027, 5, 10, 14, 35, 2, tzinfo=dt.timezone.utc),
    "fy28_buyout_funding_schedules.csv": dt.datetime(2027, 5, 10, 16, 48, 26, tzinfo=dt.timezone.utc),
    "fy28_tranche_treaty_terms.csv": dt.datetime(2027, 5, 11, 15, 11, 54, tzinfo=dt.timezone.utc),
    "buyout_pro_forma_summary_fy28.xlsx": dt.datetime(2027, 5, 12, 17, 9, 0, tzinfo=dt.timezone.utc),
    "ic_closeout_brief_may2027.txt": dt.datetime(2027, 5, 14, 13, 47, 16, tzinfo=dt.timezone.utc),
    "Laurentian_FY28_Buyout_Term_Sheet.pdf": dt.datetime(2027, 5, 14, 15, 30, 0, tzinfo=dt.timezone.utc),
}

CONTAINER_STAMPS = {
    "buyout_pro_forma_summary_fy28.xlsx": (
        "2027-05-11T18:24:00Z",
        "2027-05-12T17:09:00Z",
        "Laura Pineda",
        "Justin French",
    ),
    "Laurentian_FY28_Buyout_Term_Sheet.pdf": (
        dt.datetime(2027, 5, 13, 16, 15, 0, tzinfo=dt.timezone.utc),
        dt.datetime(2027, 5, 14, 15, 30, 0, tzinfo=dt.timezone.utc),
        "Matthew Tucker",
    ),
    "laurentian_buyout_valuation_fy28.xlsx": (
        "2027-05-15T14:18:00Z",
        "2027-05-17T16:42:00Z",
        "Megan Hamilton",
        "John Zavala",
    ),
}

DISTRACTOR_FILES = [
    "boc_corra_cad_yield_curve_2021_2027.csv",
    "montreal_toronto_backoffice_staffing_2024_2027.csv",
]

EXPECTED_TARGET_FILES = sorted(TARGET_FILE_STAMPS.keys())
