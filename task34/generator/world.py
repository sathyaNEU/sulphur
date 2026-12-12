#!/usr/bin/env python3
"""task34/generator/world.py: Shared constants, paths, vetted personas, distinct Swedish
business-day timestamps, and neutral naming helpers for Svealand Kredit- och Handelsbank AB
(Architecture 5, Sweden, SEK).

Imports all frozen policy parameters directly from generator/core.py (SEED = 3404).
Zero hyphenated entity IDs, zero legacy crosswalk aliases, zero DRAFT_2026 references.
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

SEED = core.SEED
REGIONS = list(core.REGIONS)
REGION_NAMES = dict(core.REGION_NAMES)

ORG_NAME = "Svealand Kredit- och Handelsbank AB"
BRIEF_CODE = "SKH-2027-CAF"
CURRENCY = "SEK"
BOOKS_CLOSE = "2026-12-31"
AS_OF = "2027-01-12"

BUDGET_SEKM = core.BUDGET_SEKM
SLEEVE_SEKM = core.SLEEVE_SEKM
TOP_K = core.TOP_K
HURDLE_BPS = core.HURDLE_BPS
W_WC, W_TL, W_CRE = core.W_WC, core.W_TL, core.W_CRE
LGD_WC, LGD_TL, LGD_CRE = core.LGD_WC, core.LGD_TL, core.LGD_CRE

# Frozen 2027 regional net lending margins (bps) matching core.py SEED = 3404 exactly
FILED_MARGINS = {
    "UPP": 448.7,
    "LNK": 491.1,
    "MLM": 505.0,
    "UME": 391.2,
    "ORB": 623.2,
    "JNK": 753.7,
    "KRL": 603.9,
}

REGION_COUNTIES = {
    "UPP": "Uppsala lan",
    "LNK": "Ostergotlands lan",
    "MLM": "Skane lan",
    "UME": "Vasterbottens lan",
    "ORB": "Orebro lan",
    "JNK": "Jonkopings lan",
    "KRL": "Varmlands lan",
}

# Vetted personas from cards/task34.json (guard.py names 0 issues)
PERSONAS = {
    "ccro": ("Oscar Berg", "Chief Credit Risk Officer"),
    "modelling_head": ("Marie Stromberg", "Head of Commercial Credit Modelling"),
    "corp_dir": ("Malte Lindqvist", "Regional Corporate Banking Director"),
    "audit_head": ("Dagmar Hansson", "Head of Credit Risk Validation"),
}

SME_SECTORS = [
    "PRECISION_MANUFACTURING",
    "WHOLESALE_DISTRIBUTION",
    "REGIONAL_LOGISTICS",
    "TECHNICAL_SERVICES",
    "BUILDING_INSTALLATIONS",
    "FOOD_PROCESSING",
    "FORESTRY_CONTRACTING",
    "INDUSTRIAL_MAINTENANCE",
]

CRE_PROPERTY_TYPES = [
    "LIGHT_INDUSTRIAL",
    "REGIONAL_OFFICE",
    "LOGISTICS_WAREHOUSE",
    "COMMUNITY_RETAIL",
    "MIXED_COMMERCIAL",
]

FILES = {
    "brief_pdf": "SKH_2027_SME_Credit_Allocation_Brief.pdf",
    "review_pdf": "portfolio_review_2026.pdf",
    "params_xlsx": "book_parameters_2027.xlsx",
    "cutover_txt": "archive_cutover_notes_2026q4.txt",
    "wc_closed_csv": "wc_closed_book_2022_2025.csv",
    "wc_active_csv": "wc_active_book_2026q4.csv",
    "wc_flows_csv": "wc_clearing_flows_2022_2026.csv",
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

DISTRACTOR_KEYS = ["dist_branch_csv", "dist_mortgage_xlsx", "cutover_txt"]

GOLDEN_FILES = {
    "csv": "regional_pd_and_spread_2027.csv",
    "xlsx": "svealand_sme_allocation_2027.xlsx",
    "pptx": "svealand_credit_committee_2027.pptx",
}

GOLDEN_ZIP_NAME = "task34_golden.zip"

# Distinct per-file UTC business-day timestamps (Mon-Fri, skipping Swedish holidays Jan 1 & Jan 6):
# every target file <= AS_OF (2027-01-12), every golden file in (2027-01-12, 2027-01-14].
# No two files share a created or modified stamp.
TARGET_STAMPS = {
    FILES["params_xlsx"]: (
        dt.datetime(2026, 12, 11, 9, 24, 0, tzinfo=dt.timezone.utc),
        dt.datetime(2026, 12, 14, 14, 37, 0, tzinfo=dt.timezone.utc),
    ),
    FILES["brief_pdf"]: (
        dt.datetime(2026, 12, 16, 10, 15, 0, tzinfo=dt.timezone.utc),
        dt.datetime(2026, 12, 18, 15, 42, 0, tzinfo=dt.timezone.utc),
    ),
    FILES["dist_mortgage_xlsx"]: (
        dt.datetime(2027, 1, 4, 8, 48, 0, tzinfo=dt.timezone.utc),
        dt.datetime(2027, 1, 5, 11, 26, 0, tzinfo=dt.timezone.utc),
    ),
    FILES["macro_csv"]: (
        dt.datetime(2027, 1, 4, 14, 19, 0, tzinfo=dt.timezone.utc),
        dt.datetime(2027, 1, 4, 14, 19, 0, tzinfo=dt.timezone.utc),
    ),
    FILES["wc_closed_csv"]: (
        dt.datetime(2027, 1, 5, 8, 33, 0, tzinfo=dt.timezone.utc),
        dt.datetime(2027, 1, 5, 8, 33, 0, tzinfo=dt.timezone.utc),
    ),
    FILES["wc_active_csv"]: (
        dt.datetime(2027, 1, 5, 13, 51, 0, tzinfo=dt.timezone.utc),
        dt.datetime(2027, 1, 5, 13, 51, 0, tzinfo=dt.timezone.utc),
    ),
    FILES["wc_flows_csv"]: (
        dt.datetime(2027, 1, 5, 16, 7, 0, tzinfo=dt.timezone.utc),
        dt.datetime(2027, 1, 5, 16, 7, 0, tzinfo=dt.timezone.utc),
    ),
    FILES["tl_hist_csv"]: (
        dt.datetime(2027, 1, 7, 8, 44, 0, tzinfo=dt.timezone.utc),
        dt.datetime(2027, 1, 7, 8, 44, 0, tzinfo=dt.timezone.utc),
    ),
    FILES["tl_2026_csv"]: (
        dt.datetime(2027, 1, 7, 13, 18, 0, tzinfo=dt.timezone.utc),
        dt.datetime(2027, 1, 7, 13, 18, 0, tzinfo=dt.timezone.utc),
    ),
    FILES["dist_branch_csv"]: (
        dt.datetime(2027, 1, 7, 15, 29, 0, tzinfo=dt.timezone.utc),
        dt.datetime(2027, 1, 7, 15, 29, 0, tzinfo=dt.timezone.utc),
    ),
    FILES["cre_hist_csv"]: (
        dt.datetime(2027, 1, 8, 8, 16, 0, tzinfo=dt.timezone.utc),
        dt.datetime(2027, 1, 8, 8, 16, 0, tzinfo=dt.timezone.utc),
    ),
    FILES["cre_book26_csv"]: (
        dt.datetime(2027, 1, 8, 11, 42, 0, tzinfo=dt.timezone.utc),
        dt.datetime(2027, 1, 8, 11, 42, 0, tzinfo=dt.timezone.utc),
    ),
    FILES["cre_parents_csv"]: (
        dt.datetime(2027, 1, 8, 14, 55, 0, tzinfo=dt.timezone.utc),
        dt.datetime(2027, 1, 8, 14, 55, 0, tzinfo=dt.timezone.utc),
    ),
    FILES["cre_maturity_csv"]: (
        dt.datetime(2027, 1, 11, 9, 27, 0, tzinfo=dt.timezone.utc),
        dt.datetime(2027, 1, 11, 9, 27, 0, tzinfo=dt.timezone.utc),
    ),
    FILES["review_pdf"]: (
        dt.datetime(2027, 1, 8, 16, 12, 0, tzinfo=dt.timezone.utc),
        dt.datetime(2027, 1, 11, 13, 34, 0, tzinfo=dt.timezone.utc),
    ),
    FILES["cutover_txt"]: (
        dt.datetime(2027, 1, 12, 11, 8, 0, tzinfo=dt.timezone.utc),
        dt.datetime(2027, 1, 12, 11, 8, 0, tzinfo=dt.timezone.utc),
    ),
}

GOLDEN_STAMPS = {
    GOLDEN_FILES["csv"]: (
        dt.datetime(2027, 1, 13, 9, 14, 0, tzinfo=dt.timezone.utc),
        dt.datetime(2027, 1, 13, 13, 26, 0, tzinfo=dt.timezone.utc),
    ),
    GOLDEN_FILES["xlsx"]: (
        dt.datetime(2027, 1, 13, 10, 41, 0, tzinfo=dt.timezone.utc),
        dt.datetime(2027, 1, 14, 11, 52, 0, tzinfo=dt.timezone.utc),
    ),
    GOLDEN_FILES["pptx"]: (
        dt.datetime(2027, 1, 13, 15, 9, 0, tzinfo=dt.timezone.utc),
        dt.datetime(2027, 1, 14, 15, 38, 0, tzinfo=dt.timezone.utc),
    ),
}


def iso_z(d):
    return d.astimezone(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def canonical_region(raw):
    s = str(raw).strip().upper()
    if s in REGION_NAMES:
        return s
    raise KeyError(f"Unknown regional desk code: {raw!r}")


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
