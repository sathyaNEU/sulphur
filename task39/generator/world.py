#!/usr/bin/env python3
"""task39/generator/world.py: Single source of truth for Rijnveld Spaar- en Handelsbank N.V.
(Netherlands, EUR) January 2027 severe-stress liquidity tranche sizing under ALCO-LCR-2027.
"""
import datetime as dt
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
REPO_DIR = os.path.dirname(TASK_DIR)
TARGET_DIR = os.path.join(TASK_DIR, "target")
GOLDEN_DIR = os.path.join(TASK_DIR, "golden")
WRITERS_DIR = os.path.join(REPO_DIR, ".claude", "skills", "reduce-house-fixes", "scripts", "writers")

if HERE not in sys.path:
    sys.path.insert(0, HERE)

import core  # noqa: E402

ORG_NAME = "Rijnveld Spaar- en Handelsbank N.V."
ORG_SHORT = "Rijnveld Bank"
STANDARD_CODE = "ALCO-LCR-2027"
CURRENCY = "EUR"
SEED = 39
AS_OF = "2027-01-08"
BOOKS_CLOSE = "2026-12-31"

BOOKS = list(core.BOOKS)
RESERVES = dict(core.RESERVES)
TRANCHE_EUR_M = float(core.TRANCHE_EUR_M)
LINES = {b: list(v) for b, v in core.LINES.items()}
DESKS = list(core.DESKS)
PODS_PER_BOOK = list(core.PODS_PER_BOOK)

BOOK_META = {
    "EHV-BRAB": {
        "name": "Eindhoven-Brabant",
        "province": "Noord-Brabant",
        "legacy_code": "NL-NB-11",
        "core22_code": "RSH-EHV01",
        "draft_2026_reserve_m": 82.5,
        "head_office_city": "Eindhoven",
    },
    "ARN-GELD": {
        "name": "Arnhem-Gelderland",
        "province": "Gelderland",
        "legacy_code": "NL-GE-14",
        "core22_code": "RSH-ARN02",
        "draft_2026_reserve_m": 82.0,
        "head_office_city": "Arnhem",
    },
    "GRO-NOOR": {
        "name": "Groningen-Noord",
        "province": "Groningen",
        "legacy_code": "NL-GR-19",
        "core22_code": "RSH-GRO03",
        "draft_2026_reserve_m": 84.0,
        "head_office_city": "Groningen",
    },
    "UTR-MIDD": {
        "name": "Utrecht-Midden",
        "province": "Utrecht",
        "legacy_code": "NL-UT-23",
        "core22_code": "RSH-UTR04",
        "draft_2026_reserve_m": 68.5,
        "head_office_city": "Utrecht",
    },
    "MST-LIMB": {
        "name": "Maastricht-Limburg",
        "province": "Limburg",
        "legacy_code": "NL-LI-27",
        "core22_code": "RSH-MST05",
        "draft_2026_reserve_m": 81.5,
        "head_office_city": "Maastricht",
    },
    "RTM-RIJN": {
        "name": "Rotterdam-Rijnmond",
        "province": "Zuid-Holland",
        "legacy_code": "NL-ZH-31",
        "core22_code": "RSH-RTM06",
        "draft_2026_reserve_m": 67.5,
        "head_office_city": "Rotterdam",
    },
    "ZWO-OVER": {
        "name": "Zwolle-Overijssel",
        "province": "Overijssel",
        "legacy_code": "NL-OV-35",
        "core22_code": "RSH-ZWO07",
        "draft_2026_reserve_m": 79.0,
        "head_office_city": "Zwolle",
    },
}

# Reverse alias lookup (canonical, legacy_code, core22_code -> canonical)
ALIAS_TO_BOOK = {}
for _b, _m in BOOK_META.items():
    ALIAS_TO_BOOK[_b] = _b
    ALIAS_TO_BOOK[_m["legacy_code"]] = _b
    ALIAS_TO_BOOK[_m["core22_code"]] = _b

DESK_LABELS = {
    "WD_MARITIME": "Maritime & Port Clearing Desk",
    "WD_HIGHTECH": "High-Tech & Semiconductor Treasury Desk",
    "WD_AGRO": "Agri-Food & Cooperative Trade Desk",
    "WD_ENERGY": "Energy Transition & Grid Utilities Desk",
    "WD_MUNICIPAL": "Public Sector & Municipal Waterschappen Desk",
    "WD_CROSSBORDER": "Benelux Cross-Border Institutional Desk",
}

POD_LABELS = {
    "IND_SME": "Industrial & Regional SME Sight Pod",
    "MUNI_CORP": "Local Services & Mid-Market Sight Pod",
    "AFFLUENT": "Private & Mass-Affluent Sight Pod",
}

CORP_SECTORS = [
    "MANUFACTURING",
    "LOGISTICS_TRADE",
    "AGRIBUSINESS",
    "UTILITIES_INFRA",
    "HEALTH_EDUCATION",
    "BUSINESS_SERVICES",
]

# Personas drawn via guard.py names --geo Netherlands --seed 39
PERSONAS = {
    "alm_head": ("Julius Rijntjes", "Head of ALM & Liquidity Risk"),
    "cro": ("Guusje Reijers", "Chief Risk Officer"),
    "treasury_dir": ("Josephine Lagerweij", "Director of Treasury Funding"),
    "corp_head": ("Mehmet Eckhardt", "Head of Corporate Cash Management"),
    "retail_lead": ("Rens Arent", "Retail Savings Product Lead"),
}

FILES = {
    "standard_pdf": "ALCO_LCR_2027_liquidity_stress_standard.pdf",
    "policy_xlsx": "alco_liquidity_policy_2027.xlsx",
    "scenario_csv": "alco_stress_scenario_2027.csv",
    "sight_csv": "regional_sight_deposit_daily_2022_2026.csv",
    "wholesale_csv": "wholesale_anchor_sweeps_daily_2022_2026.csv",
    "corp_legacy_csv": "corp_operational_accounts_legacy_2022_2024.csv",
    "corp_sap_csv": "corp_operational_accounts_sap_2025_2026.csv",
    "corp_rcf_csv": "corp_rcf_utilisation_weekly_2022_2026.csv",
    "corp_bs_csv": "corp_balance_sheet_dec2026.csv",
    "retail_summary_csv": "retail_term_monthly_book_summary_2022_2026.csv",
    "retail_events_csv": "retail_term_lifecycle_events_2022_2026.csv",
    "retail_active_csv": "retail_term_active_book_dec2026.csv",
    "dist_mortgage_csv": "residential_mortgage_prepayment_panel_2022_2026.csv",
    "dist_lease_xlsx": "branch_network_lease_obligations_2027.xlsx",
    "dist_it_pdf": "treasury_it_platform_budget_2027.pdf",
}

DISTRACTOR_KEYS = ["dist_mortgage_csv", "dist_lease_xlsx", "dist_it_pdf"]

GOLDEN_FILES = {
    "xlsx": "rijnveld_lcr_stress_workbook_2027.xlsx",
    "pptx": "rijnveld_alco_liquidity_briefing_2027.pptx",
}

# Distinct per-file UTC timestamps: every target file <= AS_OF (2027-01-08), every golden file after AS_OF.
# No two containers or files share a created or modified timestamp.
TARGET_STAMPS = {
    FILES["standard_pdf"]: (
        dt.datetime(2026, 12, 14, 9, 18, 0, tzinfo=dt.timezone.utc),
        dt.datetime(2026, 12, 15, 15, 42, 0, tzinfo=dt.timezone.utc),
    ),
    FILES["dist_it_pdf"]: (
        dt.datetime(2026, 11, 27, 9, 25, 0, tzinfo=dt.timezone.utc),
        dt.datetime(2026, 11, 27, 16, 18, 0, tzinfo=dt.timezone.utc),
    ),
    FILES["policy_xlsx"]: (
        dt.datetime(2026, 12, 11, 11, 8, 0, tzinfo=dt.timezone.utc),
        dt.datetime(2026, 12, 14, 14, 33, 0, tzinfo=dt.timezone.utc),
    ),
    FILES["dist_lease_xlsx"]: (
        dt.datetime(2026, 12, 17, 8, 46, 0, tzinfo=dt.timezone.utc),
        dt.datetime(2026, 12, 18, 13, 19, 0, tzinfo=dt.timezone.utc),
    ),
    FILES["scenario_csv"]: (
        dt.datetime(2026, 12, 22, 16, 5, 0, tzinfo=dt.timezone.utc),
        dt.datetime(2026, 12, 22, 16, 5, 0, tzinfo=dt.timezone.utc),
    ),
    FILES["corp_legacy_csv"]: (
        dt.datetime(2025, 1, 14, 7, 12, 0, tzinfo=dt.timezone.utc),
        dt.datetime(2025, 1, 14, 7, 12, 0, tzinfo=dt.timezone.utc),
    ),
    FILES["corp_sap_csv"]: (
        dt.datetime(2027, 1, 4, 8, 22, 0, tzinfo=dt.timezone.utc),
        dt.datetime(2027, 1, 4, 8, 22, 0, tzinfo=dt.timezone.utc),
    ),
    FILES["corp_rcf_csv"]: (
        dt.datetime(2027, 1, 4, 11, 47, 0, tzinfo=dt.timezone.utc),
        dt.datetime(2027, 1, 4, 11, 47, 0, tzinfo=dt.timezone.utc),
    ),
    FILES["corp_bs_csv"]: (
        dt.datetime(2027, 1, 5, 9, 15, 0, tzinfo=dt.timezone.utc),
        dt.datetime(2027, 1, 5, 9, 15, 0, tzinfo=dt.timezone.utc),
    ),
    FILES["wholesale_csv"]: (
        dt.datetime(2027, 1, 5, 14, 38, 0, tzinfo=dt.timezone.utc),
        dt.datetime(2027, 1, 5, 14, 38, 0, tzinfo=dt.timezone.utc),
    ),
    FILES["sight_csv"]: (
        dt.datetime(2027, 1, 6, 7, 54, 0, tzinfo=dt.timezone.utc),
        dt.datetime(2027, 1, 6, 7, 54, 0, tzinfo=dt.timezone.utc),
    ),
    FILES["retail_summary_csv"]: (
        dt.datetime(2027, 1, 6, 15, 11, 0, tzinfo=dt.timezone.utc),
        dt.datetime(2027, 1, 6, 15, 11, 0, tzinfo=dt.timezone.utc),
    ),
    FILES["retail_events_csv"]: (
        dt.datetime(2027, 1, 7, 6, 43, 0, tzinfo=dt.timezone.utc),
        dt.datetime(2027, 1, 7, 6, 43, 0, tzinfo=dt.timezone.utc),
    ),
    FILES["retail_active_csv"]: (
        dt.datetime(2027, 1, 7, 13, 29, 0, tzinfo=dt.timezone.utc),
        dt.datetime(2027, 1, 7, 13, 29, 0, tzinfo=dt.timezone.utc),
    ),
    FILES["dist_mortgage_csv"]: (
        dt.datetime(2027, 1, 8, 9, 7, 0, tzinfo=dt.timezone.utc),
        dt.datetime(2027, 1, 8, 9, 7, 0, tzinfo=dt.timezone.utc),
    ),
}

GOLDEN_STAMPS = {
    GOLDEN_FILES["xlsx"]: (
        dt.datetime(2027, 1, 9, 10, 12, 0, tzinfo=dt.timezone.utc),
        dt.datetime(2027, 1, 9, 17, 26, 0, tzinfo=dt.timezone.utc),
    ),
    GOLDEN_FILES["pptx"]: (
        dt.datetime(2027, 1, 10, 8, 41, 0, tzinfo=dt.timezone.utc),
        dt.datetime(2027, 1, 10, 14, 18, 0, tzinfo=dt.timezone.utc),
    ),
}


def iso_z(d):
    return d.astimezone(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def business_dates(n_days=1250, end_date=dt.date(2026, 12, 31)):
    """Return n_days consecutive weekday dates ending on end_date (excluding Dutch public holidays
    New Year's Day, King's Day 27 Apr, Christmas 25-26 Dec)."""
    out = []
    cur = end_date
    while len(out) < n_days:
        if cur.weekday() < 5 and (cur.month, cur.day) not in ((1, 1), (4, 27), (12, 25), (12, 26)):
            out.append(cur)
        cur -= dt.timedelta(days=1)
    out.reverse()
    return out


def forecast_business_dates(n_days=30, start_date=dt.date(2027, 1, 4)):
    """Return n_days consecutive weekday dates starting on first business day of January 2027."""
    out = []
    cur = start_date
    while len(out) < n_days:
        if cur.weekday() < 5 and (cur.month, cur.day) not in ((1, 1), (4, 27), (12, 25), (12, 26)):
            out.append(cur)
        cur += dt.timedelta(days=1)
    return out


def weekly_fridays(n_weeks=260, end_date=dt.date(2026, 12, 25)):
    """Return n_weeks consecutive weekly reporting business dates ending late December 2026,
    rolling Dutch public holidays (e.g. Christmas Day 25-26 Dec) back to the prior business day."""
    start = end_date - dt.timedelta(days=7 * (n_weeks - 1))
    out = []
    for i in range(n_weeks):
        d = start + dt.timedelta(days=7 * i)
        while d.weekday() >= 5 or (d.month, d.day) in ((1, 1), (4, 27), (12, 25), (12, 26)):
            d -= dt.timedelta(days=1)
        out.append(d)
    return out


def monthly_ym(n_months=60, start_year=2022, start_month=1):
    """Return n_months YYYY-MM strings from 2022-01 through 2026-12."""
    out = []
    y, m = start_year, start_month
    for _ in range(n_months):
        out.append(f"{y:04d}-{m:02d}")
        m += 1
        if m > 12:
            m = 1
            y += 1
    return out


def tranche_count(outflow_eur_m, book):
    """ALCO-LCR-2027 Section 2.2 discrete EUR 25.0M standby tranche formula (max 2 per book)."""
    import math
    shortfall = max(0.0, float(outflow_eur_m) - RESERVES[book])
    if shortfall <= 1e-12:
        return 0
    return min(2, int(math.ceil(shortfall / TRANCHE_EUR_M)))
