#!/usr/bin/env python3
"""task33/generator/world.py: Single source of truth for the Alpine Hydro-Chemical Monitoring
Institute (AHMI / Institut fur Alpine Hydrochemie, Switzerland, CHF) calendar-2027 statutory
water-quality compliance filing under Standard AHMI-WQM-2027.

Imports task33/generator/core.py directly without modifying any parameter, equation, threshold,
or seed. Holds station metadata, pre-2024 legacy cantonal station crosswalk aliases, reservoir
and powerhouse registers, calendar/hydrological date mappings, vetted Swiss personas, distinct
per-file timestamps, and the file manifest for target/ and golden/.
"""
import datetime as dt
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
REPO_DIR = os.path.dirname(TASK_DIR)
TARGET_DIR = os.path.join(TASK_DIR, "target")
GOLDEN_DIR = os.path.join(TASK_DIR, "golden")
WRITERS_DIR = os.path.join(REPO_DIR, ".claude", "skills", "reduce-house-fixes", "scripts", "writers")

if HERE not in sys.path:
    sys.path.insert(0, HERE)

import core  # noqa: E402

ORG_NAME = "Alpine Hydro-Chemical Monitoring Institute (AHMI)"
ORG_SHORT = "AHMI"
INSPECTORATE_NAME = "Cantonal Water Inspectorate"
STANDARD_CODE = "AHMI-WQM-2027"
CURRENCY = "CHF"
SEED = int(core.SEED)  # 3306
LINE = float(core.LINE)  # 340.0
AS_OF = "2027-01-12"
BOOKS_CLOSE = "2026-12-31"

STATIONS = list(core.STATIONS)
STATION_NAMES = dict(core.STATION_NAMES)
N_YEARS_HIST = int(core.N_YEARS_HIST)          # 5
DAYS_PER_YEAR = int(core.DAYS_PER_YEAR)        # 365
N_DAYS = int(core.N_DAYS)                      # 1825
N_WINTER_DAYS = int(core.N_WINTER_DAYS)        # 180
N_WINTER_TOTAL = N_YEARS_HIST * N_WINTER_DAYS  # 900
BLOCKS_PER_DAY_S2 = int(core.BLOCKS_PER_DAY_S2)  # 4 (6-hour blocks)
BLOCKS_PER_DAY_S3 = int(core.BLOCKS_PER_DAY_S3)  # 6 (4-hour blocks)
RHO_G = float(core.RHO_G)                      # 9810.0 N/m^3
NTU_LIMIT = 45.0
NO3_LIMIT = float(core.NO3_LIMIT)              # 5.6 mg/L
COND_LIMIT = float(core.COND_LIMIT)            # 650.0 uS/cm
SCADA_TTL_HOURS = 48                           # 8 six-hour blocks

# Non-alphabetical cantonal filing order for station registry and realism
STATION_META = {
    "ALP-ALB": {
        "name": "Albula Gorge",
        "canton_code": "GR",
        "canton_name": "Graubunden",
        "legacy_code": "GR-ALB-04",
        "scada_hub_id": "SCADA-GR02",
        "elevation_m": 1084,
        "catchment_area_km2": 312.6,
        "reservoirs": [
            ("ALP-ALB-R1", "Albula Upper Basin", 18.4, 1795, "Albula Wasserkraft AG"),
            ("ALP-ALB-R2", "Landwasser Retention", 14.2, 1612, "Albula Wasserkraft AG"),
        ],
        "powerhouses": [
            ("ALP-ALB-PH1", "Bergun High-Head Pelton", "Pelton", 32.0, "Albula Wasserkraft AG"),
            ("ALP-ALB-PH2", "Filisur Valley Francis", "Francis", 18.5, "Albula Wasserkraft AG"),
        ],
        "sondes": [
            "Albula Main Stem", "Tuors Torrent", "Landwasser Confluence",
            "Bergun Lateral", "Tischbach Creek", "Naz Spring Branch",
        ],
        "lake_name": "Lai da Palpuogna",
    },
    "ALP-BIN": {
        "name": "Binnatal Headwater",
        "canton_code": "VS",
        "canton_name": "Valais",
        "legacy_code": "VS-BIN-11",
        "scada_hub_id": "SCADA-VS05",
        "elevation_m": 1348,
        "catchment_area_km2": 248.3,
        "reservoirs": [
            ("ALP-BIN-R1", "Imfeld Storage Basin", 15.8, 1910, "Binnatal Energie AG"),
            ("ALP-BIN-R2", "Langtal Weir Pond", 11.6, 1745, "Binnatal Energie AG"),
        ],
        "powerhouses": [
            ("ALP-BIN-PH1", "Binn Upper Pelton", "Pelton", 35.0, "Binnatal Energie AG"),
            ("ALP-BIN-PH2", "Ernen Gorge Francis", "Francis", 20.0, "Binnatal Energie AG"),
        ],
        "sondes": [
            "Binna Main Channel", "Lengtal Glacial Feed", "Saflischbach Intake",
            "Kriegalpbach South", "Faldum Brook", "Giessen Meadow Reach",
        ],
        "lake_name": "Geisspfadsee",
    },
    "ALP-ENG": {
        "name": "Engelberg Aa",
        "canton_code": "OW",
        "canton_name": "Obwalden",
        "legacy_code": "OW-ENG-07",
        "scada_hub_id": "SCADA-OW01",
        "elevation_m": 992,
        "catchment_area_km2": 284.9,
        "reservoirs": [
            ("ALP-ENG-R1", "Eugenisee Intake Basin", 16.5, 1680, "Engelberg Wasserkraft AG"),
            ("ALP-ENG-R2", "Arni Alpine Reservoir", 13.1, 1540, "Engelberg Wasserkraft AG"),
        ],
        "powerhouses": [
            ("ALP-ENG-PH1", "Obermatt Upper Pelton", "Pelton", 34.0, "Engelberg Wasserkraft AG"),
            ("ALP-ENG-PH2", "Grafenort Lower Francis", "Francis", 17.5, "Engelberg Wasserkraft AG"),
        ],
        "sondes": [
            "Aa Gorge Main Gauge", "Surenen Creek", "Horbis Tributary",
            "Erlenbach Feed", "Trubbach Outlet", "Mehlbach Terrace",
        ],
        "lake_name": "Truebsee",
    },
    "ALP-KLO": {
        "name": "Klontal Outlet",
        "canton_code": "GL",
        "canton_name": "Glarus",
        "legacy_code": "GL-KLO-02",
        "scada_hub_id": "SCADA-GL03",
        "elevation_m": 847,
        "catchment_area_km2": 267.4,
        "reservoirs": [
            ("ALP-KLO-R1", "Richisau Headpond", 21.2, 1485, "Klontal Hydro AG"),
            ("ALP-KLO-R2", "Vorauen Compensation Basin", 12.9, 1210, "Klontal Hydro AG"),
        ],
        "powerhouses": [
            ("ALP-KLO-PH1", "Rhodannenberg Pelton", "Pelton", 30.0, "Klontal Hydro AG"),
            ("ALP-KLO-PH2", "Netstal Tailrace Francis", "Francis", 19.0, "Klontal Hydro AG"),
        ],
        "sondes": [
            "Lontsch Outlet Main", "Chlu Headwater", "Rossmatterbach North",
            "Sulzbach Karst Feed", "Sackberg Run", "Dejenbach Creek",
        ],
        "lake_name": "Klontalersee",
    },
    "ALP-MAG": {
        "name": "Maggia Upper",
        "canton_code": "TI",
        "canton_name": "Ticino",
        "legacy_code": "TI-MAG-19",
        "scada_hub_id": "SCADA-TI04",
        "elevation_m": 926,
        "catchment_area_km2": 341.2,
        "reservoirs": [
            ("ALP-MAG-R1", "Sambuco Upper Storage", 19.7, 1840, "Valmaggia Idro SA"),
            ("ALP-MAG-R2", "Peccia Intermediate Pond", 13.8, 1390, "Valmaggia Idro SA"),
        ],
        "powerhouses": [
            ("ALP-MAG-PH1", "Verbano High-Head Pelton", "Pelton", 36.5, "Valmaggia Idro SA"),
            ("ALP-MAG-PH2", "Cavergno Gorge Francis", "Francis", 21.5, "Valmaggia Idro SA"),
        ],
        "sondes": [
            "Maggia Main Karst Reach", "Lavizzara Branch", "Bavona Confluence",
            "Peccia Valley Creek", "Rovana North Feed", "Foroglio Spring",
        ],
        "lake_name": "Lago del Naret",
    },
    "ALP-REU": {
        "name": "Reuss Goschenen",
        "canton_code": "UR",
        "canton_name": "Uri",
        "legacy_code": "UR-REU-08",
        "scada_hub_id": "SCADA-UR01",
        "elevation_m": 1106,
        "catchment_area_km2": 389.5,
        "reservoirs": [
            ("ALP-REU-R1", "Goscheneralp Upper Basin", 24.6, 1792, "Goschenen Wasserkraft AG"),
            ("ALP-REU-R2", "Andermatt Weir Retention", 15.3, 1455, "Goschenen Wasserkraft AG"),
        ],
        "powerhouses": [
            ("ALP-REU-PH1", "Wassen High-Head Pelton", "Pelton", 38.0, "Goschenen Wasserkraft AG"),
            ("ALP-REU-PH2", "Amsteg Valley Francis", "Francis", 22.0, "Goschenen Wasserkraft AG"),
        ],
        "sondes": [
            "Reuss Main Gorge", "Goschenerreuss West", "Unteralpreuss Feed",
            "Oberalpreuss Head", "Meienreuss Lateral", "Rohrbach Creek",
        ],
        "lake_name": "Oberalpsee",
    },
    "ALP-SIM": {
        "name": "Simme Lenk",
        "canton_code": "BE",
        "canton_name": "Bern",
        "legacy_code": "BE-SIM-15",
        "scada_hub_id": "SCADA-BE06",
        "elevation_m": 1068,
        "catchment_area_km2": 295.1,
        "reservoirs": [
            ("ALP-SIM-R1", "Rezli Headwater Storage", 17.1, 1695, "Simmental Hydro AG"),
            ("ALP-SIM-R2", "Iffigen Retention Basin", 12.4, 1520, "Simmental Hydro AG"),
        ],
        "powerhouses": [
            ("ALP-SIM-PH1", "Lenk High-Head Pelton", "Pelton", 31.0, "Simmental Hydro AG"),
            ("ALP-SIM-PH2", "St. Stephan Francis", "Francis", 17.0, "Simmental Hydro AG"),
        ],
        "sondes": [
            "Simme Upper Main", "Iffigbach Tributary", "Truttlisberg Feed",
            "Wallbach Creek", "Fermelbach East", "Betelberg Run",
        ],
        "lake_name": "Iffigsee",
    },
}

ALIAS_TO_STATION = {}
for _st, _m in STATION_META.items():
    ALIAS_TO_STATION[_st] = _st
    ALIAS_TO_STATION[_m["legacy_code"]] = _st

# Vetted Swiss personas strictly from card / DESIGN_NOTE.md
PERSONAS = {
    "director": ("Marco Wirz", "Director of Catchment Hydrology and Compliance"),
    "stats_head": ("Evelin Frey", "Head of Environmental Statistics"),
    "hydro_lead": ("Hamza Weber", "Lead Hydropower Sediment and Discharge Engineer"),
    "chem_lead": ("Joanna Bachmann", "Senior Aquatic Chemistry and Telemetry Specialist"),
    "grid_eng": ("Andrea Roth", "Hydropower Dispatch and Hydraulic Operations Analyst"),
}

FILES = {
    "standard_pdf": "AHMI-WQM-2027_Statutory_Compliance_Standard.pdf",
    "notice_docx": "AHMI_Cantonal_Filing_Notice_2026Q4.docx",
    "crosswalk_csv": "station_code_crosswalk.csv",
    "turbidity_csv": "turbidity_daily_2022_2026.csv",
    "flushing_csv": "hydropower_flushing_log_2022_2026.csv",
    "reservoir_csv": "reservoir_catchment_map.csv",
    "hydrology_csv": "alpine_hydrology_daily_2022_2026.csv",
    "flush_plan_xlsx": "concession_flushing_plan_2027.xlsx",
    "nitrate_csv": "nitrate_catchment_6h_2022_2026.csv",
    "refresh_csv": "subsonde_refresh_events_2022_2026.csv",
    "weights_csv": "subsonde_hydro_weights.csv",
    "lab_csv": "lab_ic_reference_splits_2022_2026.csv",
    "nitrate_plan_xlsx": "nitrate_basin_plan_2027.xlsx",
    "cond_csv": "conductivity_daily_2022_2026.csv",
    "dispatch_csv": "powerhouse_dispatch_4h_2022_2026.csv",
    "powerhouse_csv": "powerhouse_catchment_register.csv",
    "peaking_plan_xlsx": "gschg_hydropeaking_plan_2027.xlsx",
    "dist_gw_csv": "alpine_groundwater_temperature_2022_2026.csv",
    "dist_lake_csv": "cantonal_lake_bathymetry_survey_2025.csv",
}

DISTRACTOR_KEYS = ["dist_gw_csv", "dist_lake_csv"]

GOLDEN_FILES = {
    "xlsx": "ahmi_compliance_grid_2027.xlsx",
    "pptx": "ahmi_inspectorate_briefing_2027.pptx",
}

# Distinct per-file UTC timestamps (every target file <= AS_OF 2027-01-12, minute-precision :00Z).
# Every golden file after AS_OF (2027-01-13..2027-01-14). Zero collisions across all timestamps.
TARGET_STAMPS = {
    FILES["standard_pdf"]: (
        dt.datetime(2026, 12, 18, 9, 14, 0, tzinfo=dt.timezone.utc),
        dt.datetime(2026, 12, 19, 16, 22, 0, tzinfo=dt.timezone.utc),
    ),
    FILES["notice_docx"]: (
        dt.datetime(2026, 12, 21, 10, 5, 0, tzinfo=dt.timezone.utc),
        dt.datetime(2026, 12, 22, 14, 48, 0, tzinfo=dt.timezone.utc),
    ),
    FILES["flush_plan_xlsx"]: (
        dt.datetime(2026, 12, 16, 8, 32, 0, tzinfo=dt.timezone.utc),
        dt.datetime(2026, 12, 18, 13, 15, 0, tzinfo=dt.timezone.utc),
    ),
    FILES["nitrate_plan_xlsx"]: (
        dt.datetime(2026, 12, 16, 11, 47, 0, tzinfo=dt.timezone.utc),
        dt.datetime(2026, 12, 18, 14, 29, 0, tzinfo=dt.timezone.utc),
    ),
    FILES["peaking_plan_xlsx"]: (
        dt.datetime(2026, 12, 17, 9, 11, 0, tzinfo=dt.timezone.utc),
        dt.datetime(2026, 12, 18, 15, 41, 0, tzinfo=dt.timezone.utc),
    ),
    FILES["crosswalk_csv"]: (
        dt.datetime(2026, 11, 24, 9, 20, 0, tzinfo=dt.timezone.utc),
        dt.datetime(2026, 11, 24, 9, 20, 0, tzinfo=dt.timezone.utc),
    ),
    FILES["reservoir_csv"]: (
        dt.datetime(2026, 11, 26, 14, 8, 0, tzinfo=dt.timezone.utc),
        dt.datetime(2026, 11, 26, 14, 8, 0, tzinfo=dt.timezone.utc),
    ),
    FILES["weights_csv"]: (
        dt.datetime(2026, 12, 2, 11, 33, 0, tzinfo=dt.timezone.utc),
        dt.datetime(2026, 12, 2, 11, 33, 0, tzinfo=dt.timezone.utc),
    ),
    FILES["powerhouse_csv"]: (
        dt.datetime(2026, 12, 4, 15, 52, 0, tzinfo=dt.timezone.utc),
        dt.datetime(2026, 12, 4, 15, 52, 0, tzinfo=dt.timezone.utc),
    ),
    FILES["dist_lake_csv"]: (
        dt.datetime(2025, 10, 17, 13, 27, 0, tzinfo=dt.timezone.utc),
        dt.datetime(2025, 10, 17, 13, 27, 0, tzinfo=dt.timezone.utc),
    ),
    FILES["flushing_csv"]: (
        dt.datetime(2027, 1, 4, 8, 17, 0, tzinfo=dt.timezone.utc),
        dt.datetime(2027, 1, 4, 8, 17, 0, tzinfo=dt.timezone.utc),
    ),
    FILES["hydrology_csv"]: (
        dt.datetime(2027, 1, 5, 7, 44, 0, tzinfo=dt.timezone.utc),
        dt.datetime(2027, 1, 5, 7, 44, 0, tzinfo=dt.timezone.utc),
    ),
    FILES["turbidity_csv"]: (
        dt.datetime(2027, 1, 5, 14, 12, 0, tzinfo=dt.timezone.utc),
        dt.datetime(2027, 1, 5, 14, 12, 0, tzinfo=dt.timezone.utc),
    ),
    FILES["nitrate_csv"]: (
        dt.datetime(2027, 1, 6, 8, 39, 0, tzinfo=dt.timezone.utc),
        dt.datetime(2027, 1, 6, 8, 39, 0, tzinfo=dt.timezone.utc),
    ),
    FILES["refresh_csv"]: (
        dt.datetime(2027, 1, 6, 15, 5, 0, tzinfo=dt.timezone.utc),
        dt.datetime(2027, 1, 6, 15, 5, 0, tzinfo=dt.timezone.utc),
    ),
    FILES["lab_csv"]: (
        dt.datetime(2027, 1, 7, 10, 26, 0, tzinfo=dt.timezone.utc),
        dt.datetime(2027, 1, 7, 10, 26, 0, tzinfo=dt.timezone.utc),
    ),
    FILES["cond_csv"]: (
        dt.datetime(2027, 1, 8, 9, 18, 0, tzinfo=dt.timezone.utc),
        dt.datetime(2027, 1, 8, 9, 18, 0, tzinfo=dt.timezone.utc),
    ),
    FILES["dispatch_csv"]: (
        dt.datetime(2027, 1, 8, 16, 43, 0, tzinfo=dt.timezone.utc),
        dt.datetime(2027, 1, 8, 16, 43, 0, tzinfo=dt.timezone.utc),
    ),
    FILES["dist_gw_csv"]: (
        dt.datetime(2027, 1, 11, 11, 2, 0, tzinfo=dt.timezone.utc),
        dt.datetime(2027, 1, 11, 11, 2, 0, tzinfo=dt.timezone.utc),
    ),
}

GOLDEN_STAMPS = {
    GOLDEN_FILES["xlsx"]: (
        dt.datetime(2027, 1, 13, 9, 24, 0, tzinfo=dt.timezone.utc),
        dt.datetime(2027, 1, 13, 16, 48, 0, tzinfo=dt.timezone.utc),
    ),
    GOLDEN_FILES["pptx"]: (
        dt.datetime(2027, 1, 14, 8, 35, 0, tzinfo=dt.timezone.utc),
        dt.datetime(2027, 1, 14, 15, 12, 0, tzinfo=dt.timezone.utc),
    ),
}


def iso_z(d):
    return d.astimezone(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def hist_365_dates():
    """Return exactly 1,825 standard 365-day hydrological calendar dates covering 2022..2026
    (excluding 29 February 2024 per the AHMI-WQM-2027 365-day reference calendar convention).
    """
    out = []
    for y in range(2022, 2027):
        d = dt.date(y, 1, 1)
        end = dt.date(y, 12, 31)
        while d <= end:
            if not (d.month == 2 and d.day == 29):
                out.append(d)
            d += dt.timedelta(days=1)
    assert len(out) == N_DAYS, len(out)
    return out


def doy_to_2027_date(doy0):
    """Map 0-based day-of-year (0..364) to calendar 2027 date."""
    return dt.date(2027, 1, 1) + dt.timedelta(days=int(doy0))


def winter_dates_and_perm():
    """Return (dates_900, seasons_900, perm_to_core_idx) for the five closed 180-day alpine
    winter road-salting seasons WY2022..WY2026 (31 October through 28 April, 27 April in leap
    year 2024; 900 winter days total).

    This 5-season window carries exactly 644 Mon-Fri weekdays and 256 Sat-Sun weekend days,
    matching core.py's d % 7 < 5 (644) and d % 7 >= 5 (256) 1-to-1 so historical weekday
    peaking aligns strictly with real calendar Mondays-Fridays and reproduces core.py to 0.0000h.
    """
    dates = []
    seasons = []
    for wy in range(2022, 2027):
        start = dt.date(wy - 1, 10, 31)
        for k in range(N_WINTER_DAYS):
            dates.append(start + dt.timedelta(days=k))
            seasons.append(f"WY{wy}")
    assert len(dates) == N_WINTER_TOTAL
    core_wkdy = [d for d in range(N_WINTER_TOTAL) if d % 7 < 5]
    core_wknd = [d for d in range(N_WINTER_TOTAL) if d % 7 >= 5]
    assert len(core_wkdy) == sum(d.weekday() < 5 for d in dates) == 644
    assert len(core_wknd) == sum(d.weekday() >= 5 for d in dates) == 256

    perm = np.zeros(N_WINTER_TOTAL, dtype=int)
    wi = we = 0
    for j, d in enumerate(dates):
        if d.weekday() < 5:
            perm[j] = core_wkdy[wi]
            wi += 1
        else:
            perm[j] = core_wknd[we]
            we += 1
    assert wi == 644 and we == 256
    return dates, seasons, perm


def load_core_world(seed=SEED):
    return core.world(seed)


def call_tuple(totals_by_station):
    return tuple(1 if float(totals_by_station[st]) >= LINE else 0 for st in STATIONS)


def call_string(totals_by_station):
    flagged = [st for st in STATIONS if float(totals_by_station[st]) >= LINE]
    routine = [st for st in STATIONS if float(totals_by_station[st]) < LINE]
    return f"{len(flagged)} Flagged ({', '.join(flagged) or 'none'}) | {len(routine)} Routine ({', '.join(routine) or 'none'})"
