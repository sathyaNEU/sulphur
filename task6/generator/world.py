#!/usr/bin/env python3
"""task6/generator/world.py (Architecture 15): Shared constants, Austrian industrial world,
non-house-template filenames, distinct Europe/Vienna container stamps, and frozen core imports.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import core as CORE  # noqa: E402

SEED = CORE.SEED  # 61501
AS_OF = "2027-01-15"
ARCHIVE_START = "2024-01-01"
ARCHIVE_END = "2026-12-31"
RATIFIED_REV_DATE = "2026-12-10"
SUPERSEDED_REV_DATE = "2026-09-18"
TREATY_PERIOD = "FY2028"

ORG = "Danube Industrial Systems Mutual GmbH"
ORG_SHORT = "Danube Industrial Systems Mutual"
BASIS_NAME = "Danube FY2028 Underwriting Basis"

# Personas strictly from guard.py names --geo "Austria" --seed 61501
PEOPLE = {
    "chief_uw": "Markus Eberl",
    "trustee_sec": "Anja Pock",
    "field_eng": "Marvin Stock",
    "claims_dir": "Veronika Amon",
    "ops_plan": "Paulina Oberndorfer",
    "actuary": "Max Jungwirth",
    "finance": "Patrik Walder",
}

CLASSES = list(CORE.CLASSES)

CLASS_META = {
    "Hydraulic Actuators": {"abbr": "HYD", "primary_province": "Upper Austria", "unit_prefix": "DISU1", "nom_win_hrs": 8.0},
    "Switchgear Breakers": {"abbr": "SWG", "primary_province": "Vienna",        "unit_prefix": "DISU2", "nom_win_hrs": 7.5},
    "Cryogenic Valves":    {"abbr": "CRY", "primary_province": "Styria",        "unit_prefix": "DISU3", "nom_win_hrs": 9.0},
    "Optical Encoders":    {"abbr": "OPT", "primary_province": "Lower Austria", "unit_prefix": "DISU4", "nom_win_hrs": 6.5},
    "Centrifugal Pumps":   {"abbr": "CEN", "primary_province": "Upper Austria", "unit_prefix": "DISU5", "nom_win_hrs": 8.5},
    "Compressor Trains":   {"abbr": "CMP", "primary_province": "Carinthia",     "unit_prefix": "DISU6", "nom_win_hrs": 10.0},
    "Pressure Manifolds":  {"abbr": "PRM", "primary_province": "Vorarlberg",    "unit_prefix": "DISU7", "nom_win_hrs": 8.0},
}

PROVINCES = [
    "Upper Austria",
    "Vienna",
    "Styria",
    "Lower Austria",
    "Carinthia",
    "Vorarlberg",
    "Salzburg",
    "Tyrol",
]

ADJUSTER_DESKS = ["Linz Desk", "Vienna Desk", "Graz Desk", "St. Poelten Desk"]

# Fixed worksheet editions (Step 2)
WORKSHEET_META = [
    ("WS_1", 16.0,  "Edition I (Compact Field Appraisal Form)",   "2024-01-01"),
    ("WS_2", 42.0,  "Edition II (Standard Field Appraisal Form)", "2024-01-01"),
    ("WS_3", 126.0, "Edition III (Extended Field Appraisal Form)", "2024-01-01"),
]

BRACKET_LABELS = [
    "UNDER_22K",
    "22K_TO_45K",
    "45K_TO_85K",
    "85K_TO_135K",
    "135K_TO_200K",
    "200K_AND_OVER",
]

# Weights and retention lines (frozen in core.py)
W1 = CORE.W1
W2 = CORE.W2
W3 = CORE.W3
LINE_RETAIN = CORE.LINES[0]   # 265.0 EUR k
LINE_CEDE = CORE.LINES[1]     # 365.0 EUR k
S2_THRESH = CORE.S2_THRESH    # 85.0 EUR k
SLA_TOL = CORE.SLA_TOL        # 2.0 hours/day
T_DAYS = int(CORE.T_DAYS)     # 1096
T_SPLIT = int(CORE.T_SPLIT)   # 731

TIER_LABELS = {
    "Retain":    "Retain (Self-Insure)",
    "Co-Insure": "Co-Insure (50% Quota Share)",
    "Cede":      "Cede (Full Reinsurance)",
}

# 14 target files (0/6 house-template tells: NO regional hyphen codes, NO 2027_*_standard.pdf,
# NO crosswalk file/sheet, NO DRAFT_2026 2027 plan XLSX)
FILES = {
    "basis_pdf":     "danube_fy2028_underwriting_basis.pdf",
    "briefing_docx": "trustees_treaty_briefing_note_dec2026.docx",
    "unit_reg":      "installed_unit_register.csv",
    "inspections":   "field_diagnostic_inspections_2024_2026.csv",
    "appraisals":    "field_appraisal_brackets_2024_2026.csv",
    "ws_assign":     "intake_worksheet_assignments.csv",
    "ws_sched":      "worksheet_reference_schedule.csv",
    "daily_load":    "daily_load_exceedances_2024_2026.csv",
    "unit_events":   "unit_disruption_events_2024_2026.csv",
    "service_log":   "service_batch_log_2024_2026.csv",
    "timetable":     "fy2028_servicing_timetable.csv",
    "dist_wages":    "austrian_industrial_wage_index_2024_2026.csv",
    "dist_office":   "vienna_office_energy_and_lease_ledger.xlsx",
    "dist_customs":  "spare_parts_customs_tariff_schedule.csv",
}

DISTRACTOR_FILES = [
    FILES["dist_wages"],
    FILES["dist_office"],
    FILES["dist_customs"],
]

GOLDEN_FILES = {
    "xlsx": "danube_fy2028_reliability_model.xlsx",
    "pptx": "danube_fy2028_committee_briefing.pptx",
}

# Distinct per-file stamps (all pack files <= 2027-01-14; all golden files 2027-01-16..2027-01-18)
# No two files share a created or modified timestamp.
import datetime as _dt
from zoneinfo import ZoneInfo as _ZoneInfo
_TZ_AT = _ZoneInfo("Europe/Vienna")

def _at(y, mo, d, h, mi, s):
    return _dt.datetime(y, mo, d, h, mi, s, tzinfo=_TZ_AT)

PDF_STAMP = (
    "danube_fy2028_underwriting_basis.pdf",
    PEOPLE["chief_uw"],
    _at(2026, 12, 16, 9, 42, 0),
    _at(2026, 12, 16, 10, 14, 0),
)
DOCX_STAMP = (
    "trustees_treaty_briefing_note_dec2026.docx",
    PEOPLE["trustee_sec"],
    PEOPLE["chief_uw"],
    "2026-12-14T14:18:00Z",
    "2026-12-15T10:07:00Z",
)
DIST_XLSX_STAMP = (
    "vienna_office_energy_and_lease_ledger.xlsx",
    PEOPLE["finance"],
    PEOPLE["finance"],
    "2027-01-04T08:31:12Z",
    "2027-01-04T15:19:44Z",
)

GOLDEN_XLSX_STAMP = (
    GOLDEN_FILES["xlsx"],
    PEOPLE["actuary"],
    PEOPLE["chief_uw"],
    "2027-01-16T11:24:18Z",
    "2027-01-17T16:43:05Z",
)
GOLDEN_PPTX_STAMP = (
    GOLDEN_FILES["pptx"],
    PEOPLE["chief_uw"],
    PEOPLE["trustee_sec"],
    "2027-01-17T18:12:30Z",
    "2027-01-18T09:37:51Z",
)

# Aware datetime fallback mtimes for CSV exports (PDF/DOCX/XLSX/PPTX read own container stamps)

TARGET_MTIMES = {
    FILES["ws_sched"]:     _at(2024, 1, 3, 8, 15, 22),
    FILES["timetable"]:    _at(2026, 12, 17, 14, 26, 11),
    FILES["dist_customs"]: _at(2027, 1, 4, 10, 12, 47),
    FILES["dist_wages"]:   _at(2027, 1, 5, 9, 48, 19),
    FILES["unit_reg"]:     _at(2027, 1, 7, 11, 33, 8),
    FILES["ws_assign"]:    _at(2027, 1, 7, 15, 21, 40),
    FILES["appraisals"]:   _at(2027, 1, 8, 13, 4, 55),
    FILES["service_log"]:  _at(2027, 1, 11, 10, 47, 16),
    FILES["daily_load"]:   _at(2027, 1, 11, 16, 52, 33),
    FILES["unit_events"]:  _at(2027, 1, 12, 17, 18, 4),
    FILES["inspections"]:  _at(2027, 1, 13, 14, 9, 27),
}

GOLDEN_MTIMES = {}
