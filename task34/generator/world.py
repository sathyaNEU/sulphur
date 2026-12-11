#!/usr/bin/env python3
"""task34/generator/world.py: Single source of truth for Svealand Kredit- och Handelsbank AB
(Sweden, SEK) 2027 SEK 900M SME credit-expansion capital allocation under SKH-CRD-2027.

Imports all frozen stochastic parameters, weights, LGDs, hurdle, and regional structure directly
from task34/generator/core.py (SEED = 3404). Never redraws or alters any core parameter.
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

ORG_NAME = "Svealand Kredit- och Handelsbank AB"
ORG_SHORT = "Svealand Kredit"
STANDARD_CODE = "SKH-CRD-2027"
CURRENCY = "SEK"
SEED = int(core.SEED)
AS_OF = "2027-01-12"
BOOKS_CLOSE = "2026-12-31"

REGIONS = list(core.REGIONS)
REGION_NAMES = dict(core.REGION_NAMES)
WC_TIERS = list(core.WC_TIERS)
WC_YEARS = list(core.WC_YEARS)
WC_MACRO = dict(core.WC_MACRO)
CRE_YEARS = list(core.CRE_YEARS)

BUDGET_SEKM = float(core.BUDGET_SEKM)
SLEEVE_SEKM = float(core.SLEEVE_SEKM)
TOP_K = int(core.TOP_K)
HURDLE_BPS = float(core.HURDLE_BPS)
W_WC = float(core.W_WC)
W_TL = float(core.W_TL)
W_CRE = float(core.W_CRE)
LGD_WC = float(core.LGD_WC)
LGD_TL = float(core.LGD_TL)
LGD_CRE = float(core.LGD_CRE)

# Exact filed 2027 regional net lending margins (bps) frozen by core.py on SEED = 3404
FILED_MARGINS_BPS = {
    "UPP": 459.5,
    "LNK": 534.6,
    "MLM": 507.1,
    "UME": 400.0,
    "ORB": 590.8,
    "JNK": 784.6,
    "KRL": 621.8,
}

# Superseded DRAFT_2026 working margin schedule (retained for governance audit traceability only)
DRAFT_2026_MARGINS_BPS = {
    "UPP": 442.0,
    "LNK": 518.5,
    "MLM": 491.0,
    "UME": 414.5,
    "ORB": 608.0,
    "JNK": 769.0,
    "KRL": 637.5,
}

REGION_META = {
    "UPP": {
        "name": "Uppsala",
        "county": "Uppsala lan",
        "legacy_code": "SE-UP-01",
        "core_alias": "SKH-UPP",
        "city_alias": "Uppsala Desk",
    },
    "LNK": {
        "name": "Linkoping",
        "county": "Ostergotlands lan",
        "legacy_code": "SE-LN-02",
        "core_alias": "SKH-LNK",
        "city_alias": "Linkoping Desk",
    },
    "MLM": {
        "name": "Malmo",
        "county": "Skane lan",
        "legacy_code": "SE-ML-03",
        "core_alias": "SKH-MLM",
        "city_alias": "Malmo Desk",
    },
    "UME": {
        "name": "Umea",
        "county": "Vasterbottens lan",
        "legacy_code": "SE-UM-04",
        "core_alias": "SKH-UME",
        "city_alias": "Umea Desk",
    },
    "ORB": {
        "name": "Orebro",
        "county": "Orebro lan",
        "legacy_code": "SE-OR-05",
        "core_alias": "SKH-ORB",
        "city_alias": "Orebro Desk",
    },
    "JNK": {
        "name": "Jonkoping",
        "county": "Jonkopings lan",
        "legacy_code": "SE-JN-06",
        "core_alias": "SKH-JNK",
        "city_alias": "Jonkoping Desk",
    },
    "KRL": {
        "name": "Karlstad",
        "county": "Varmlands lan",
        "legacy_code": "SE-KR-07",
        "core_alias": "SKH-KRL",
        "city_alias": "Karlstad Desk",
    },
}

ALIAS_TO_REGION = {}
for _r, _m in REGION_META.items():
    for _tok in (
        _r,
        _r.lower(),
        _m["legacy_code"],
        _m["legacy_code"].lower(),
        _m["core_alias"],
        _m["core_alias"].lower(),
        _m["name"],
        _m["name"].lower(),
        _m["city_alias"],
        _m["city_alias"].lower(),
    ):
        ALIAS_TO_REGION[_tok] = _r

SME_SECTORS = [
    "PRECISION_ENGINEERING",
    "WHOLESALE_DISTRIBUTION",
    "TIMBER_FORESTRY",
    "FOOD_PROCESSING",
    "REGIONAL_LOGISTICS",
    "INDUSTRIAL_SERVICES",
    "TECHNICAL_CONSULTING",
    "CONSTRUCTION_TRADES",
]

CRE_PROPERTY_TYPES = [
    "LIGHT_INDUSTRIAL",
    "OFFICE_REGIONAL",
    "LOGISTICS_WAREHOUSE",
    "MIXED_COMMERCIAL",
    "RETAIL_GALLERIA",
]

# Vetted Swedish personas strictly matching cards/task34.json world.people
PERSONAS = {
    "ccro": ("Oscar Berg", "Chief Credit Risk Officer"),
    "modelling_head": ("Marie Stromberg", "Head of Commercial Credit Modelling"),
    "corp_dir": ("Kenneth Larsson", "Regional Corporate Banking Director"),
    "audit_head": ("Dagmar Hansson", "Head of Credit Audit and Model Validation"),
}

FILES = {
    "standard_pdf": "SKH_CRD_2027_credit_expansion_standard.pdf",
    "closeout_pdf": "close_out_summary_2026.pdf",
    "audit_txt": "audit_correspondence_2026q4.txt",
    "params_xlsx": "book_parameters_2027.xlsx",
    "wc_waves_csv": "wc_origination_waves_2022_2026.csv",
    "wc_universe_csv": "sme_deposit_universe_2022_2026.csv",
    "wc_unbanked_csv": "sme_unbanked_pool_2026q4.csv",
    "macro_csv": "macro_credit_index_2022_2027.csv",
    "tl_hist_csv": "tl_quarterly_ratings_2022_2025.csv",
    "tl_2026_csv": "tl_quarterly_ratings_2026.csv",
    "cre_hist_csv": "cre_spv_history_2022_2025.csv",
    "cre_book26_csv": "cre_spv_book_2026q4.csv",
    "cre_parents_csv": "parent_group_register.csv",
    "cre_maturity_csv": "nordic_debt_maturity_schedule.csv",
    "dist_branch_csv": "branch_staffing_and_premises_2026.csv",
    "dist_mortgage_xlsx": "retail_mortgage_arrears_benchmark_2026.xlsx",
}

DISTRACTOR_KEYS = ["dist_branch_csv", "dist_mortgage_xlsx"]

GOLDEN_FILES = {
    "csv": "regional_pd_and_spread_2027.csv",
    "xlsx": "svealand_sme_allocation_2027.xlsx",
    "pptx": "svealand_credit_committee_2027.pptx",
}

GOLDEN_ZIP_NAME = "task34_golden.zip"

# Distinct per-file UTC timestamps: every target file <= AS_OF (2027-01-12), every golden file > AS_OF.
# No two files share a created or modified timestamp.
TARGET_STAMPS = {
    FILES["standard_pdf"]: (
        dt.datetime(2026, 12, 16, 9, 14, 0, tzinfo=dt.timezone.utc),
        dt.datetime(2026, 12, 18, 15, 28, 0, tzinfo=dt.timezone.utc),
    ),
    FILES["params_xlsx"]: (
        dt.datetime(2026, 12, 11, 10, 42, 0, tzinfo=dt.timezone.utc),
        dt.datetime(2026, 12, 14, 16, 19, 0, tzinfo=dt.timezone.utc),
    ),
    FILES["dist_mortgage_xlsx"]: (
        dt.datetime(2027, 1, 3, 8, 36, 0, tzinfo=dt.timezone.utc),
        dt.datetime(2027, 1, 4, 13, 52, 0, tzinfo=dt.timezone.utc),
    ),
    FILES["closeout_pdf"]: (
        dt.datetime(2027, 1, 8, 11, 21, 0, tzinfo=dt.timezone.utc),
        dt.datetime(2027, 1, 9, 14, 47, 0, tzinfo=dt.timezone.utc),
    ),
    FILES["audit_txt"]: (
        dt.datetime(2027, 1, 11, 16, 8, 0, tzinfo=dt.timezone.utc),
        dt.datetime(2027, 1, 11, 16, 8, 0, tzinfo=dt.timezone.utc),
    ),
    FILES["macro_csv"]: (
        dt.datetime(2027, 1, 5, 7, 45, 0, tzinfo=dt.timezone.utc),
        dt.datetime(2027, 1, 5, 7, 45, 0, tzinfo=dt.timezone.utc),
    ),
    FILES["wc_universe_csv"]: (
        dt.datetime(2027, 1, 5, 13, 17, 0, tzinfo=dt.timezone.utc),
        dt.datetime(2027, 1, 5, 13, 17, 0, tzinfo=dt.timezone.utc),
    ),
    FILES["wc_waves_csv"]: (
        dt.datetime(2027, 1, 6, 8, 29, 0, tzinfo=dt.timezone.utc),
        dt.datetime(2027, 1, 6, 8, 29, 0, tzinfo=dt.timezone.utc),
    ),
    FILES["wc_unbanked_csv"]: (
        dt.datetime(2027, 1, 6, 14, 53, 0, tzinfo=dt.timezone.utc),
        dt.datetime(2027, 1, 6, 14, 53, 0, tzinfo=dt.timezone.utc),
    ),
    FILES["tl_hist_csv"]: (
        dt.datetime(2027, 1, 7, 9, 12, 0, tzinfo=dt.timezone.utc),
        dt.datetime(2027, 1, 7, 9, 12, 0, tzinfo=dt.timezone.utc),
    ),
    FILES["tl_2026_csv"]: (
        dt.datetime(2027, 1, 7, 15, 38, 0, tzinfo=dt.timezone.utc),
        dt.datetime(2027, 1, 7, 15, 38, 0, tzinfo=dt.timezone.utc),
    ),
    FILES["cre_hist_csv"]: (
        dt.datetime(2027, 1, 8, 7, 56, 0, tzinfo=dt.timezone.utc),
        dt.datetime(2027, 1, 8, 7, 56, 0, tzinfo=dt.timezone.utc),
    ),
    FILES["cre_book26_csv"]: (
        dt.datetime(2027, 1, 8, 16, 41, 0, tzinfo=dt.timezone.utc),
        dt.datetime(2027, 1, 8, 16, 41, 0, tzinfo=dt.timezone.utc),
    ),
    FILES["cre_parents_csv"]: (
        dt.datetime(2027, 1, 9, 10, 5, 0, tzinfo=dt.timezone.utc),
        dt.datetime(2027, 1, 9, 10, 5, 0, tzinfo=dt.timezone.utc),
    ),
    FILES["cre_maturity_csv"]: (
        dt.datetime(2027, 1, 10, 11, 33, 0, tzinfo=dt.timezone.utc),
        dt.datetime(2027, 1, 10, 11, 33, 0, tzinfo=dt.timezone.utc),
    ),
    FILES["dist_branch_csv"]: (
        dt.datetime(2027, 1, 7, 11, 44, 0, tzinfo=dt.timezone.utc),
        dt.datetime(2027, 1, 7, 11, 44, 0, tzinfo=dt.timezone.utc),
    ),
}

GOLDEN_STAMPS = {
    GOLDEN_FILES["csv"]: (
        dt.datetime(2027, 1, 13, 9, 18, 0, tzinfo=dt.timezone.utc),
        dt.datetime(2027, 1, 13, 14, 12, 0, tzinfo=dt.timezone.utc),
    ),
    GOLDEN_FILES["xlsx"]: (
        dt.datetime(2027, 1, 13, 11, 44, 0, tzinfo=dt.timezone.utc),
        dt.datetime(2027, 1, 14, 16, 37, 0, tzinfo=dt.timezone.utc),
    ),
    GOLDEN_FILES["pptx"]: (
        dt.datetime(2027, 1, 14, 10, 9, 0, tzinfo=dt.timezone.utc),
        dt.datetime(2027, 1, 15, 13, 51, 0, tzinfo=dt.timezone.utc),
    ),
}


def iso_z(d):
    return d.astimezone(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def canonical_region(raw):
    s = str(raw).strip()
    if s in ALIAS_TO_REGION:
        return ALIAS_TO_REGION[s]
    sl = s.lower()
    if sl in ALIAS_TO_REGION:
        return ALIAS_TO_REGION[sl]
    raise KeyError(f"Unknown regional code: {raw!r}")


# Invented Swedish commercial property holding-group naming components (4 distinct shapes,
# neutral Nordic topographical & civic roots, zero overlap with real Swedish real-estate firms
# and zero person-name pairs).
_HOLDING_PREFIXES = [
    "Almdal", "Asklund", "Barkvik", "Bjorkholm", "Brammar", "Dalskar", "Ekstrand", "Fagervik",
    "Furuvik", "Granbacka", "Granskog", "Hageby", "Hallvik", "Hesselby", "Holmstad", "Hultvik",
    "Kallberg", "Klippholm", "Korsvik", "Kvarnby", "Lillvik", "Lindholm", "Ljungdal", "Lunden",
    "Malmvik", "Mossberg", "Myrbacka", "Norrvik", "Nygard", "Ostervik", "Ronnback", "Svartholm",
    "Sjogard", "Skarholm", "Skogsdal", "Solbacka", "Stenskar", "Strandby", "Sunnansjo", "Tallvik",
    "Tornby", "Torpvik", "Kullvik", "Ullstad", "Valby", "Vesterdal", "Vikholm", "Angsby",
]
_HOLDING_CORES = [
    "Industri", "Kvarter", "Lager", "Handels", "Kontors", "Logistik", "Verkstad", "Hantverk",
    "Park", "Gards", "Brygg", "Torg", "Stations", "Hamn", "Bruks", "Magasin",
]
_HOLDING_REG_TAGS = {
    "UPP": ["Uppland", "Fyris", "Roslagen"],
    "LNK": ["Ostgota", "Roxen", "Stangan"],
    "MLM": ["Oresund", "Sydkust", "Slatts"],
    "UME": ["Bottnia", "Umedal", "Norrland"],
    "ORB": ["Narke", "Hjalmar", "Bergslag"],
    "JNK": ["Vatter", "Smaland", "Taberg"],
    "KRL": ["Klaralv", "Vaner", "Varmland"],
}


def make_parent_name(idx, reg, rng):
    """Generate varied Swedish commercial property holding names in 4 distinct syntactic shapes."""
    pref = _HOLDING_PREFIXES[(idx * 7 + int(rng.integers(0, len(_HOLDING_PREFIXES)))) % len(_HOLDING_PREFIXES)]
    core_w = _HOLDING_CORES[(idx * 5 + int(rng.integers(0, len(_HOLDING_CORES)))) % len(_HOLDING_CORES)]
    rtag = _HOLDING_REG_TAGS[reg][idx % len(_HOLDING_REG_TAGS[reg])]
    shape = idx % 4
    if shape == 0:
        return f"{pref} {core_w}fastigheter AB"
    if shape == 1:
        return f"AB {rtag} {pref} Forvaltning"
    if shape == 2:
        return f"{pref} & {rtag} Lokaler Holding AB"
    return f"Fastighetsbolaget {pref} {core_w} {idx % 97 + 10} AB"


def swedish_business_dates_in_year(year):
    """Return sorted weekday dates in calendar year excluding fixed Swedish public holidays."""
    fixed_holidays = {(1, 1), (1, 6), (5, 1), (6, 6), (12, 24), (12, 25), (12, 26), (12, 31)}
    d = dt.date(year, 1, 1)
    end = dt.date(year, 12, 31)
    out = []
    while d <= end:
        if d.weekday() < 5 and (d.month, d.day) not in fixed_holidays:
            out.append(d)
        d += dt.timedelta(days=1)
    return out


def swedish_q4_business_dates_in_year(year):
    """Return sorted weekday dates in Oct 1 .. Dec 19 of calendar year for annual Q4 campaign booking
    so every facility's 12-month default window closes on or before Dec 19 of performance_year."""
    d = dt.date(year, 10, 1)
    end = dt.date(year, 12, 19)
    out = []
    while d <= end:
        if d.weekday() < 5:
            out.append(d)
        d += dt.timedelta(days=1)
    return out
