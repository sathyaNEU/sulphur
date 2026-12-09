"""Shared world definitions, entity mappings, exact calendar helpers, and distinct Prague timestamps for task22 v5."""
import datetime as dt
from zoneinfo import ZoneInfo

import core

ORG = "Moravske Teplarenske Site a.s."
ORG_SHORT = "MTS"
TZ = ZoneInfo("Europe/Prague")
AS_OF = "2027-01-08"

PEOPLE = {
    "planning": "Antonín Kratochvíl",
    "operations": "Helena Petrová",
    "analytics": "Kamila Valentová",
    "finance": "Ján Kraus",
}

BASIN_NAMES = {
    0: "MORAVA_SOUTH",
    1: "DYJE_CENTRAL",
    2: "VYSO_HIGHLAND",
}
BASIN_IDX = {v: k for k, v in BASIN_NAMES.items()}

LEGACY_LOOP = {
    "Dolina": "JM-01",
    "Bystrice": "JM-02",
    "Kamenice": "JM-03",
    "Slatina": "JM-04",
    "Brezova": "JM-05",
    "Hradiste": "JM-06",
    "Skalka": "JM-07",
    "Luhy": "JM-08",
}
LEGACY_TO_CANON = {v: k for k, v in LEGACY_LOOP.items()}

LOOP_PREFIX = {
    "Brezova": "BRE",
    "Bystrice": "BYS",
    "Dolina": "DOL",
    "Hradiste": "HRA",
    "Kamenice": "KAM",
    "Luhy": "LUH",
    "Skalka": "SKA",
    "Slatina": "SLA",
}

EPOCH_S3 = dt.datetime(2021, 1, 1, 0, 0, 0)  # t=4.5 -> 2025-07-01 12:00, t=6.0 -> 2026-12-31 00:00
CUTOVER_S3_TS = dt.datetime(2025, 7, 1, 12, 0, 0)
END_S3_TS = dt.datetime(2026, 12, 31, 0, 0, 0)
END_S3_2025_TS = dt.datetime(2025, 12, 31, 0, 0, 0)


def s3_t_to_dt(t_yr):
    """Map continuous core.py S3 time in years (origin 2021-01-01 00:00, 365-day year) to exact timestamp."""
    return EPOCH_S3 + dt.timedelta(seconds=round(float(t_yr) * 365.0 * 86400.0))


def s3_dt_to_t(ts):
    """Invert timestamp back to continuous core.py S3 years."""
    return (ts - EPOCH_S3).total_seconds() / (365.0 * 86400.0)


def week_to_date(yr_idx, wk_of_yr, base_year=1997):
    """Map (yr_idx, wk_of_yr in 0..51) to calendar date within base_year + yr_idx."""
    cal_yr = base_year + int(yr_idx)
    return dt.date(cal_yr, 1, 1) + dt.timedelta(days=7 * int(wk_of_yr))


def halfday_to_date(yr_offset, day_of_yr, base_year=2021):
    """Map (yr_offset, day_of_yr in 0..364) to calendar date within base_year + yr_offset."""
    cal_yr = base_year + int(yr_offset)
    return dt.date(cal_yr, 1, 1) + dt.timedelta(days=int(day_of_yr))


def branch_canon_id(loop_name, local_j):
    return f"{LOOP_PREFIX[loop_name]}-TR{local_j + 1:02d}"


def branch_legacy_id(loop_name, local_j):
    return f"OLD-{LEGACY_LOOP[loop_name]}-{local_j + 1:02d}"


def substation_id_str(loop_name, s_idx):
    return f"SUB-{LOOP_PREFIX[loop_name]}-{s_idx + 1:03d}"


# Distinct per-file stamps in Europe/Prague, all strictly <= AS_OF (2027-01-08) and all weekdays
FILE_STAMPS = {
    "schedule_dh7_capital_standard.pdf": (
        PEOPLE["planning"],
        dt.datetime(2026, 11, 16, 10, 12, 0, tzinfo=TZ),
        dt.datetime(2026, 11, 18, 15, 24, 0, tzinfo=TZ),
    ),
    "mts_telemetry_and_dispatch_protocol.pdf": (
        PEOPLE["operations"],
        dt.datetime(2026, 11, 20, 9, 30, 0, tzinfo=TZ),
        dt.datetime(2026, 11, 24, 14, 18, 0, tzinfo=TZ),
    ),
    "schedule_dh7_tariffs_2027.xlsx": (
        PEOPLE["planning"],
        dt.datetime(2026, 11, 26, 11, 4, 0, tzinfo=TZ),
        dt.datetime(2026, 12, 2, 16, 42, 0, tzinfo=TZ),
    ),
    "loop_asset_and_branch_register.xlsx": (
        PEOPLE["operations"],
        dt.datetime(2026, 12, 7, 8, 52, 0, tzinfo=TZ),
        dt.datetime(2026, 12, 14, 13, 36, 0, tzinfo=TZ),
    ),
    "supply_temp_schedule_2027.xlsx": (
        PEOPLE["planning"],
        dt.datetime(2026, 12, 15, 10, 18, 0, tzinfo=TZ),
        dt.datetime(2026, 12, 18, 17, 6, 0, tzinfo=TZ),
    ),
    "erp_loop_code_crosswalk.csv": (
        PEOPLE["operations"],
        dt.datetime(2026, 12, 21, 9, 14, 22, tzinfo=TZ),
        dt.datetime(2026, 12, 21, 9, 14, 22, tzinfo=TZ),
    ),
    "customer_billing_arrears_summary_2026.xlsx": (
        PEOPLE["finance"],
        dt.datetime(2026, 12, 29, 14, 20, 0, tzinfo=TZ),
        dt.datetime(2027, 1, 4, 9, 42, 0, tzinfo=TZ),
    ),
    "fleet_service_van_mileage_2026.csv": (
        PEOPLE["finance"],
        dt.datetime(2027, 1, 4, 8, 32, 14, tzinfo=TZ),
        dt.datetime(2027, 1, 4, 8, 32, 14, tzinfo=TZ),
    ),
    "chp_coal_biomass_fuel_mix_2021_2026.csv": (
        PEOPLE["operations"],
        dt.datetime(2027, 1, 4, 11, 16, 48, tzinfo=TZ),
        dt.datetime(2027, 1, 4, 11, 16, 48, tzinfo=TZ),
    ),
    "trunk_branch_thermal_telemetry_2019_2026.csv": (
        PEOPLE["operations"],
        dt.datetime(2027, 1, 4, 15, 44, 12, tzinfo=TZ),
        dt.datetime(2027, 1, 4, 15, 44, 12, tzinfo=TZ),
    ),
    "chmi_moravia_hydro_1997_2026.csv": (
        PEOPLE["planning"],
        dt.datetime(2027, 1, 5, 9, 28, 36, tzinfo=TZ),
        dt.datetime(2027, 1, 5, 9, 28, 36, tzinfo=TZ),
    ),
    "scada_hydraulic_halfday_2021_2026.csv": (
        PEOPLE["operations"],
        dt.datetime(2027, 1, 5, 14, 52, 8, tzinfo=TZ),
        dt.datetime(2027, 1, 5, 14, 52, 8, tzinfo=TZ),
    ),
    "substation_valve_register_2026.csv": (
        PEOPLE["operations"],
        dt.datetime(2027, 1, 6, 10, 12, 40, tzinfo=TZ),
        dt.datetime(2027, 1, 6, 10, 12, 40, tzinfo=TZ),
    ),
    "substation_valve_visits_2021_2026.csv": (
        PEOPLE["operations"],
        dt.datetime(2027, 1, 6, 15, 38, 18, tzinfo=TZ),
        dt.datetime(2027, 1, 6, 15, 38, 18, tzinfo=TZ),
    ),
    "historical_operating_summary_2021_2026.xlsx": (
        PEOPLE["finance"],
        dt.datetime(2027, 1, 7, 9, 10, 0, tzinfo=TZ),
        dt.datetime(2027, 1, 7, 16, 22, 0, tzinfo=TZ),
    ),
}

GOLDEN_STAMPS = {
    "schedule_dh7_conformed_loops_2027.csv": (
        PEOPLE["analytics"],
        dt.datetime(2027, 1, 12, 11, 24, 16, tzinfo=TZ),
        dt.datetime(2027, 1, 12, 11, 24, 16, tzinfo=TZ),
    ),
    "mts_2027_modernization_slate.xlsx": (
        PEOPLE["analytics"],
        dt.datetime(2027, 1, 12, 15, 40, 0, tzinfo=TZ),
        dt.datetime(2027, 1, 13, 10, 18, 0, tzinfo=TZ),
    ),
}

PACK_MTIMES = {k: v[2] for k, v in FILE_STAMPS.items()}
GOLDEN_MTIMES = {k: v[2] for k, v in GOLDEN_STAMPS.items()}

DISTRACTOR_FILES = [
    "chp_coal_biomass_fuel_mix_2021_2026.csv",
    "customer_billing_arrears_summary_2026.xlsx",
    "fleet_service_van_mileage_2026.csv",
]
