#!/usr/bin/env python3
"""Shared domain constants, file map, and Belgian business-day stamps for task6 (Architecture 18)."""
import datetime as dt
from zoneinfo import ZoneInfo

ORG = "Schelde Procesinstallaties NV"
GEOGRAPHY = "Belgium"
CURRENCY = "EUR"
ZONE = "Europe/Brussels"
TZ = ZoneInfo(ZONE)

SEED = 61801
PLAN_YEAR = 2027
AS_OF = "2026-12-31"
ARCHIVE_START = "2022-01-01"
ARCHIVE_END = "2026-12-31"

# Personas generated via guard.py names --geo Belgium --seed 61801 (pure ASCII)
PEOPLE = {
    "director": "Gert Demuynck",
    "metrology": "Jesse Dekeyser",
    "seals": "Nancy Michiels",
    "thermal": "Virginie Rombaut",
    "controller": "Herman Voet",
}

SITES = (
    ("Antwerp", 742),
    ("Ghent", 681),
    ("Leuven", 563),
    ("Mechelen", 514),
)

QUARTERS = ("2027-Q1", "2027-Q2", "2027-Q3", "2027-Q4")

CAMPAIGN_META = {
    "2027-Q1": {
        "campaign_code": "CMP_Q1_2027",
        "alloy_grade": "316Ti-CR1",
        "thermal_regime": "Winter Schelde Intake",
        "season_window": "Q1",
        "pm_interval_days": 720,
    },
    "2027-Q2": {
        "campaign_code": "CMP_Q2_2027",
        "alloy_grade": "316Ti-CR2",
        "thermal_regime": "Spring Transition Intake",
        "season_window": "Q2",
        "pm_interval_days": 480,
    },
    "2027-Q3": {
        "campaign_code": "CMP_Q3_2027",
        "alloy_grade": "321H-CR3",
        "thermal_regime": "Summer Peak Intake",
        "season_window": "Q3",
        "pm_interval_days": 165,
    },
    "2027-Q4": {
        "campaign_code": "CMP_Q4_2027",
        "alloy_grade": "347H-CR4",
        "thermal_regime": "Autumn Cooling Intake",
        "season_window": "Q4",
        "pm_interval_days": 110,
    },
}

FILES = {
    "spec_pdf": "SP_Covenant_2027_Specification.pdf",
    "circular_docx": "engineering_operations_circular_dec2026.docx",
    "sqlite_db": "metrology_and_skid_register.sqlite",
    "field_csv": "field_inline_sensor_inspections_2026.csv",
    "seals_csv": "seal_replacement_lifecycle_2022_2026.csv",
    "idle_tsv": "ambient_circulation_baseline_2023_2026.tsv",
    "active_csv": "active_thermal_telemetry_2023_2026.csv",
    "schedule_json": "covenant_2027_schedule.json",
    "alloy_json": "flanders_alloy_supplier_certificates.json",
    "operator_xlsx": "operator_pressure_vessel_certifications.xlsx",
    "tariff_txt": "antwerp_port_cryogenic_tariff_bulletin.txt",
}

DISTRACTOR_FILES = (
    FILES["alloy_json"],
    FILES["operator_xlsx"],
    FILES["tariff_txt"],
)

GOLDEN_FILES = {
    "json": "schelde_2027_covenant_forecast.json",
    "xlsx": "schelde_2027_distribution_workbook.xlsx",
}


def _brussels(y, m, d, H, M, S=0):
    return dt.datetime(y, m, d, H, M, S, tzinfo=TZ)


# Distinct stamps for every container and every target export (strictly on or before 2026-12-31)
SPEC_CREATED = _brussels(2026, 12, 11, 10, 14, 0)
SPEC_MODIFIED = _brussels(2026, 12, 14, 15, 32, 0)

CIRCULAR_CREATED_UTC = "2026-12-16T08:40:00Z"
CIRCULAR_MODIFIED_UTC = "2026-12-17T14:22:00Z"

OP_XLSX_CREATED_UTC = "2026-12-09T09:15:00Z"
OP_XLSX_MODIFIED_UTC = "2026-12-18T11:48:00Z"

TARGET_MTIMES = {
    FILES["spec_pdf"]: SPEC_MODIFIED,
    FILES["circular_docx"]: _brussels(2026, 12, 17, 15, 22, 0),
    FILES["operator_xlsx"]: _brussels(2026, 12, 18, 12, 48, 0),
    FILES["schedule_json"]: _brussels(2026, 12, 15, 16, 5, 18),
    FILES["alloy_json"]: _brussels(2026, 12, 21, 10, 17, 42),
    FILES["tariff_txt"]: _brussels(2026, 12, 22, 14, 9, 30),
    FILES["sqlite_db"]: _brussels(2026, 12, 31, 17, 42, 14),
    FILES["field_csv"]: _brussels(2026, 12, 31, 18, 11, 26),
    FILES["seals_csv"]: _brussels(2026, 12, 31, 18, 24, 52),
    FILES["idle_tsv"]: _brussels(2026, 12, 31, 18, 37, 8),
    FILES["active_csv"]: _brussels(2026, 12, 31, 18, 49, 34),
}

# Distinct golden stamps strictly after archive close 2026-12-31
GOLDEN_XLSX_CREATED_UTC = "2027-01-04T09:12:00Z"
GOLDEN_XLSX_MODIFIED_UTC = "2027-01-05T15:36:00Z"

GOLDEN_MTIMES = {
    GOLDEN_FILES["json"]: _brussels(2027, 1, 5, 16, 18, 44),
    GOLDEN_FILES["xlsx"]: _brussels(2027, 1, 5, 16, 36, 0),
}
