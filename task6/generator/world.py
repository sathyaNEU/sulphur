#!/usr/bin/env python3
"""task6/generator/world.py (Architecture 16): Shared constants for Pohjola Massatutkimus Oy
(Tampere and Turku, Finland; EUR; 2026 quality-guarantee surcharge dial setting).
Non-house-template filenames, authorized Finnish personas, distinct Europe/Helsinki stamps,
and frozen core.py imports.
"""
import datetime as _dt
import os
import sys
from zoneinfo import ZoneInfo as _ZoneInfo

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import core as CORE  # noqa: E402

SEED = CORE.SEED  # 61601
AS_OF = "2025-10-20"
ARCHIVE_START = "2023-01-01"
ARCHIVE_END = "2025-09-30"
RATIFIED_DATE = "2025-10-14"
PRELIM_DATE = "2025-08-29"
PLAN_YEAR = 2026

ORG = "Pohjola Massatutkimus Oy"
ORG_SHORT = "Pohjola Massatutkimus"
SPEC_NAME = "Pohjola 2026 Bulk-Mineral Quality Tariff Specification"

# Personas strictly from guard.py names --geo "Finland" --seed 61601
PEOPLE = {
    "qa_head":     "Reino Voutilainen",
    "ops_chair":   "Birgitta Koistinen",
    "plant_eng":   "Aapo Väisänen",
    "lab_lead":    "Liisa Koski",
    "control_eng": "Airi Myllymäki",
    "stat_lead":   "Jani Lappalainen",
    "finance":     "Tapio Karvinen",
}

STREAMS = list(CORE.STREAMS)

STREAM_META = {
    "Quartz Sand":         {"site": "Turku Terminal",  "silo": "Silo-A", "planned_kt_2026": 420.0, "lot_prefix": "QS"},
    "Feldspar Fines":      {"site": "Tampere Works",   "silo": "Silo-B", "planned_kt_2026": 310.0, "lot_prefix": "FF"},
    "Dolomite Gravel":     {"site": "Turku Terminal",  "silo": "Silo-C", "planned_kt_2026": 510.0, "lot_prefix": "DG"},
    "Olivine Grit":        {"site": "Tampere Works",   "silo": "Silo-D", "planned_kt_2026": 285.0, "lot_prefix": "OG"},
    "Talc Powder":         {"site": "Tampere Works",   "silo": "Silo-E", "planned_kt_2026": 240.0, "lot_prefix": "TP"},
    "Apatite Concentrate": {"site": "Turku Terminal",  "silo": "Silo-F", "planned_kt_2026": 365.0, "lot_prefix": "AC"},
}

# Frozen model constants from core.py
W1 = CORE.W1
W2 = CORE.W2
W3 = CORE.W3
LINES = list(CORE.LINES)          # [12.0, 18.0, 24.0]
DIALS = ["EUR 12/kt", "EUR 18/kt", "EUR 24/kt", "EUR 30/kt"]
DIAL_EUR = {"EUR 12/kt": 12, "EUR 18/kt": 18, "EUR 24/kt": 24, "EUR 30/kt": 30}
C_CRIT = CORE.C_CRIT              # 14.0
M_TARGET = CORE.M_TARGET          # 32000.0 (64t barge = 32,000 x 2-kg spear equivalents)
N_DAYS = int(CORE.N_DAYS)         # 1004 (2023-01-01 .. 2025-09-30)
DAY_SPLIT = int(CORE.DAY_SPLIT)   # 731  (2023-01-01 .. 2024-12-31)
RHO_CUTS = CORE.RHO_CUTS          # (1300.0, 1600.0)

# 12 target files across 4 categories (PDF, DOCX, CSV, XLSX); 0/6 house-template tells
FILES = {
    "spec_pdf":      "pohjola_2026_tariff_specification.pdf",
    "memo_docx":     "tampere_operations_committee_note_oct2025.docx",
    "lot_assays":    "lot_impurity_assays_2023_2025.csv",
    "sampling_logs": "field_sampling_logs_2023_2025.csv",
    "fallback":      "controller_fallback_spells_2023_2025.csv",
    "cache_cfg":     "controller_cache_config_history_2023_2025.csv",
    "silo_daily":    "silo_discharge_quality_2023_2025.csv",
    "kiln_batches":  "kiln_discharge_batches_2023_2025.csv",
    "schedule_2026": "operating_schedule_2026.csv",
    "quarry_2026":   "quarry_2026_bench_assays.csv",
    "dist_rail":     "finnish_rail_freight_tariffs_2023_2025.csv",
    "dist_energy":   "tampere_turku_energy_and_barge_costs_2023_2025.xlsx",
}

DISTRACTOR_FILES = [
    FILES["dist_rail"],
    FILES["dist_energy"],
]

GOLDEN_FILES = {
    "json": "pohjola_2026_surcharge_dials.json",
    "xlsx": "pohjola_2026_distribution_workbook.xlsx",
}

# Distinct per-file Europe/Helsinki business-day timestamps (all pack files <= 2025-10-17;
# all golden files 2025-10-21..2025-10-22; zero weekend or Finnish holiday dates).
_TZ_FI = _ZoneInfo("Europe/Helsinki")


def _fi(y, mo, d, h, mi, s):
    return _dt.datetime(y, mo, d, h, mi, s, tzinfo=_TZ_FI)


PDF_STAMP = (
    FILES["spec_pdf"],
    PEOPLE["qa_head"],
    _fi(2025, 10, 15, 9, 18, 0),
    _fi(2025, 10, 15, 10, 44, 0),
)
DOCX_STAMP = (
    FILES["memo_docx"],
    PEOPLE["ops_chair"],
    PEOPLE["qa_head"],
    "2025-10-16T08:22:00Z",
    "2025-10-16T11:36:00Z",
)
DIST_XLSX_STAMP = (
    FILES["dist_energy"],
    PEOPLE["finance"],
    PEOPLE["finance"],
    "2025-10-08T07:45:12Z",
    "2025-10-08T13:14:29Z",
)
GOLDEN_XLSX_STAMP = (
    GOLDEN_FILES["xlsx"],
    PEOPLE["stat_lead"],
    PEOPLE["qa_head"],
    "2025-10-21T09:12:40Z",
    "2025-10-22T14:27:15Z",
)

# Aware datetime fallback mtimes for non-container files (CSV/JSON); containers use own stamps
TARGET_MTIMES = {
    FILES["dist_rail"]:     _fi(2025, 10, 6, 9, 34, 18),
    FILES["quarry_2026"]:   _fi(2025, 10, 7, 14, 11, 52),
    FILES["cache_cfg"]:     _fi(2025, 10, 9, 10, 22, 41),
    FILES["fallback"]:      _fi(2025, 10, 9, 15, 48, 7),
    FILES["silo_daily"]:    _fi(2025, 10, 10, 11, 19, 33),
    FILES["kiln_batches"]:  _fi(2025, 10, 10, 16, 42, 5),
    FILES["sampling_logs"]: _fi(2025, 10, 13, 10, 5, 49),
    FILES["lot_assays"]:    _fi(2025, 10, 13, 14, 53, 12),
    FILES["schedule_2026"]: _fi(2025, 10, 14, 16, 17, 28),
}

GOLDEN_MTIMES = {
    GOLDEN_FILES["json"]:   _fi(2025, 10, 22, 15, 8, 44),
}
