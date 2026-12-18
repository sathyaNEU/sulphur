#!/usr/bin/env python3
"""task33/generator/world.py: Unified constants, calendar helpers, personas, and file manifest for VMAMC (Arch 11)."""
import datetime as dt
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import core  # noqa: E402

TASK_DIR = os.path.abspath(os.path.join(HERE, ".."))
REPO_DIR = os.path.abspath(os.path.join(TASK_DIR, ".."))
TARGET_DIR = os.path.join(TASK_DIR, "target")
GOLDEN_DIR = os.path.join(TASK_DIR, "golden")
TARGET_ZIP = os.path.join(TASK_DIR, "target.zip")
GOLDEN_ZIP = os.path.join(TASK_DIR, "task33_golden.zip")
FIGURES_JSON = os.path.join(HERE, "figures.json")
EFFORT_JSON = os.path.join(HERE, "effort.json")
SUBMISSION_MD = os.path.join(TASK_DIR, "submission.md")
METADATA_JSON = os.path.join(TASK_DIR, "metadata.json")
PROMPT_TXT = os.path.join(TASK_DIR, "prompt.txt")
DESIGN_NOTE_MD = os.path.join(TASK_DIR, "DESIGN_NOTE.md")

WRITERS_DIR = os.path.join(REPO_DIR, ".claude", "skills", "reduce-house-fixes", "scripts", "writers")
if WRITERS_DIR not in sys.path:
    sys.path.insert(0, WRITERS_DIR)

SEED = core.SEED_DEFAULT  # 3311
AS_OF_DATE = "2027-01-12"
ORG_NAME = "Vest-Midt Airshed Monitoring Cooperative"
ORG_SHORT = "VMAMC"
CURRENCY = "NOK"
DOCKET_REF = "VMAMC-QA-2027-014"
MANUAL_REF = "VMAMC-QAM-REV4"

# Personas strictly from guard.py names (registered in cards/task33.json v11)
PERSONAS = {
    "qa_coord": "Malin Ahmed",
    "field_lead": "Irene Rasmussen",
    "lab_chemist": "Mathias Arnesen",
    "telemetry_eng": "Cecilie Simonsen",
    "inspector": "Gunn Berge",
    "dispatcher": "Linn Eriksen",
}

TARGET_FILES = {
    "qa_manual": "VMAMC_QA_Accreditation_Manual_Rev4.docx",
    "notice_eml": "inspectorate_2027_filing_notice.eml",
    "lab_memo": "calibration_lab_technical_memo_2025.txt",
    "ops_notes": "field_ops_handoff_notes_2024_2026.txt",
    "no2_csv": "continuous_telemetry_hourly_2024_2026.csv",
    "o3_csv": "daily_o3_watchdog_historian_2024_2026.csv",
    "span_csv": "automated_zero_span_checks_2024_2026.csv",
    "wo_ndjson": "field_service_work_orders_2024_2026.ndjson",
    "cyl_tsv": "gas_cylinder_metrology_ledger_2024_2026.tsv",
    "pm25_tsv": "colocated_reference_samplers_2024_2026.tsv",
    "registry_json": "station_master_registry_2026.json",
    "dist_meteo": "ambient_meteorology_precip_2024_2026.tsv",
    "dist_hvac": "station_shelter_hvac_telemetry_2024_2026.json",
}

DISTRACTOR_FILES = [
    TARGET_FILES["dist_meteo"],
    TARGET_FILES["dist_hvac"],
]

GOLDEN_FILES = {
    "report_docx": "vmamc_auto_qa_determination_2027.docx",
    "register_csv": "vmamc_conformed_network_qa_2026.csv",
    "audit_xlsx": "vmamc_qa_conformance_audit_2026.xlsx",
}

# Distinct authentic timestamps strictly <= AS_OF_DATE for target files and after AS_OF_DATE for goldens
PACK_MTIMES = {
    TARGET_FILES["qa_manual"]:     "2026-12-09T14:22:00Z",
    TARGET_FILES["notice_eml"]:    "2027-01-05T09:14:37Z",
    TARGET_FILES["lab_memo"]:      "2025-12-16T15:41:09Z",
    TARGET_FILES["ops_notes"]:     "2027-01-08T16:08:52Z",
    TARGET_FILES["no2_csv"]:       "2027-01-06T07:32:14Z",
    TARGET_FILES["o3_csv"]:        "2027-01-06T08:19:45Z",
    TARGET_FILES["span_csv"]:      "2027-01-06T09:05:27Z",
    TARGET_FILES["wo_ndjson"]:     "2027-01-07T11:47:33Z",
    TARGET_FILES["cyl_tsv"]:       "2027-01-07T13:26:11Z",
    TARGET_FILES["pm25_tsv"]:      "2027-01-09T10:53:40Z",
    TARGET_FILES["registry_json"]: "2027-01-04T12:15:06Z",
    TARGET_FILES["dist_meteo"]:    "2027-01-08T10:04:19Z",
    TARGET_FILES["dist_hvac"]:     "2027-01-09T14:38:22Z",
}

GOLDEN_MTIMES = {
    GOLDEN_FILES["register_csv"]: "2027-01-16T13:44:12Z",
    GOLDEN_FILES["audit_xlsx"]:   "2027-01-18T16:17:29Z",
    GOLDEN_FILES["report_docx"]:  "2027-01-19T11:28:00Z",
}

EPOCH_START = dt.date(2024, 1, 1)  # day 0 = 2024-01-01; day 731 = 2026-01-01; day 1095 = 2026-12-31


def day_to_date(abs_day):
    return EPOCH_START + dt.timedelta(days=int(abs_day))


def day_to_iso(abs_day):
    return day_to_date(abs_day).isoformat()


def date_to_day(iso_str):
    return (dt.date.fromisoformat(iso_str) - EPOCH_START).days


def hour_2026_to_iso(hr_idx):
    base = dt.datetime(2026, 1, 1, 0, 0, 0, tzinfo=dt.timezone.utc)
    t = base + dt.timedelta(hours=int(hr_idx))
    return t.strftime("%Y-%m-%dT%H:%M:%SZ")


def day_hr_to_iso(abs_day, hr_float):
    base = dt.datetime(2024, 1, 1, 0, 0, 0, tzinfo=dt.timezone.utc)
    secs = int(round(float(abs_day) * 86400.0 + float(hr_float) * 3600.0))
    t = base + dt.timedelta(seconds=secs)
    return t.strftime("%Y-%m-%dT%H:%M:%SZ")


# Non-leaking hardware metadata (orthogonal to true_firmware so analyzer model never leaks AUTO_SPAN/CHECK_ONLY)
ANALYZER_MODELS = {
    "STN-ASK": "Thermo 42iQ", "STN-SOT": "Thermo 42i",  "STN-LAK": "Thermo 42iQ",
    "STN-OSV": "Thermo 42i",  "STN-OYG": "Thermo 42iQ", "STN-FAN": "Thermo 42iQ",
    "STN-VOS": "Thermo 42i",  "STN-NOR": "Thermo 42i",  "STN-FLA": "Thermo 42iQ",
    "STN-SOG": "Thermo 42i",  "STN-ARD": "Thermo 42iQ", "STN-FOR": "Thermo 42i",
    "STN-ORK": "Thermo 42iQ", "STN-MEL": "Thermo 42i",  "STN-OPP": "Thermo 42iQ",
    "STN-SUN": "Thermo 42i",  "STN-GAU": "Thermo 42iQ", "STN-REN": "Thermo 42i",
    "STN-LAD": "Thermo 42i",  "STN-MAL": "Thermo 42iQ", "STN-STJ": "Thermo 42i",
    "STN-LEV": "Thermo 42iQ", "STN-STE": "Thermo 42i",  "STN-VER": "Thermo 42iQ",
    "STN-BRY": "Thermo 42i",  "STN-KVA": "Thermo 42i",
}

STATION_ELEV_M = {
    "STN-ASK": 24,  "STN-SOT": 31,  "STN-LAK": 18,  "STN-OSV": 42,  "STN-OYG": 19,  "STN-FAN": 68,
    "STN-VOS": 84,  "STN-NOR": 38,  "STN-FLA": 26,  "STN-SOG": 49,  "STN-ARD": 62,  "STN-FOR": 55,
    "STN-ORK": 47,  "STN-MEL": 61,  "STN-OPP": 548, "STN-SUN": 29,  "STN-GAU": 112, "STN-REN": 386,
    "STN-LAD": 35,  "STN-MAL": 28,  "STN-STJ": 33,  "STN-LEV": 22,  "STN-STE": 25,  "STN-VER": 19,
    "STN-BRY": 16,  "STN-KVA": 74,
}

STATION_LATLON = {
    "STN-ASK": (60.412, 5.218),  "STN-SOT": (60.356, 5.041),  "STN-LAK": (60.385, 5.294),
    "STN-OSV": (60.186, 5.472),  "STN-OYG": (60.548, 4.862),  "STN-FAN": (60.279, 5.341),
    "STN-VOS": (60.629, 6.414),  "STN-NOR": (60.371, 6.146),  "STN-FLA": (60.863, 7.114),
    "STN-SOG": (61.229, 7.101),  "STN-ARD": (61.236, 7.702),  "STN-FOR": (61.452, 5.857),
    "STN-ORK": (63.298, 9.846),  "STN-MEL": (63.287, 10.278), "STN-OPP": (62.594, 9.691),
    "STN-SUN": (62.675, 8.562),  "STN-GAU": (63.091, 10.289), "STN-REN": (62.825, 9.998),
    "STN-LAD": (63.448, 10.449), "STN-MAL": (63.436, 10.676), "STN-STJ": (63.469, 10.917),
    "STN-LEV": (63.746, 11.299), "STN-STE": (64.015, 11.495), "STN-VER": (63.793, 11.481),
    "STN-BRY": (60.398, 5.324),  "STN-KVA": (60.312, 6.085),
}

GATE_SPECS = [
    ("P1_VestKyst_NO2_Excd",    "Pillar 1: NO2",   "Vest-Kyst",      "Annual valid NO2 exceedances (> 200 ug/m^3)",       18.0, "<=", "hours/yr"),
    ("P1_MidtDal_NO2_Capt",     "Pillar 1: NO2",   "Midt-Dal",       "Annual valid NO2 calendar data capture",             90.0, ">=", "%"),
    ("P1_NordTrond_NO2_Excd",   "Pillar 1: NO2",   "Nord-Trondelag", "Annual valid NO2 exceedances (> 200 ug/m^3)",       18.0, "<=", "hours/yr"),
    ("P2_BergenVest_O3_Cost",   "Pillar 2: O3",    "Bergen-Vest",    "2027 projected O3 watchdog depot QA cost",           1.50, "<=", "NOK M/yr"),
    ("P2_TrondMidt_O3_Cost",    "Pillar 2: O3",    "Trondheim-Midt", "2027 projected O3 watchdog depot QA cost",           1.50, "<=", "NOK M/yr"),
    ("P2_SognIndre_O3_Cost",    "Pillar 2: O3",    "Sogn-Indre",     "2027 projected O3 watchdog depot QA cost",           1.50, "<=", "NOK M/yr"),
    ("P3_FjordIndre_PM25_Days", "Pillar 3: PM2.5", "Fjord-Indre",    "Annual 24h PM2.5 exceedance days (> 25.0 ug/m^3)",  12.0, "<=", "days/yr"),
    ("P3_MidtDal_PM25_Days",    "Pillar 3: PM2.5", "Midt-Dal",       "Annual 24h PM2.5 exceedance days (> 25.0 ug/m^3)",  12.0, "<=", "days/yr"),
    ("P3_VestKyst_PM25_Days",   "Pillar 3: PM2.5", "Vest-Kyst",      "Annual 24h PM2.5 exceedance days (> 25.0 ug/m^3)",  12.0, "<=", "days/yr"),
    ("P3_NordTrond_PM25_Days",  "Pillar 3: PM2.5", "Nord-Trondelag", "Annual 24h PM2.5 exceedance days (> 25.0 ug/m^3)",  12.0, "<=", "days/yr"),
]


def load_world(seed=SEED):
    return core.simulate_network(seed=seed)
