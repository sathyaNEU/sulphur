#!/usr/bin/env python3
"""task6/generator/world.py (Architecture 10): Institutional constants, Chilean Patagonian fjord
aquaculture metadata, file names, distinct container timestamps, and frozen core.py references
for Consorcio Acuicola Austral S.A. (CAA).
"""
import datetime as dt
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import core  # noqa: E402

ORG = "Consorcio Acuicola Austral S.A."
SHORT_ORG = "CAA"
STANDARD_ID = "CAA-BIO-2027"
AS_OF = "2027-01-14"
UTC = dt.timezone.utc

SEED = core.SEED  # 60999
ZONES = list(core.ZONES)  # ["CAL-01", "ANC-02", "QUE-03", "CHA-04", "MEL-05", "CIS-06", "AYS-07"]
ZONE_NAMES = dict(core.ZONE_NAMES)
S1_REGIMES = list(core.S1_REGIMES)  # ["ESTUARINE_LOW_SAL", "MIXED_SHELF", "OCEANIC_HIGH_SAL"]
STRAINS = ["ATLANTIC_STD", "COHO_HIGH_SENS"]
CAGE_CLASSES = ["STANDARD_PEN", "DEEP_OCEAN_PEN"]
EXIT_OUTCOMES = ["RECOVERED", "MORTALITY_LOSS", "EMERGENCY_WELLBOAT_DIVERSION"]

# North-to-south geographical Patagonian fjord metadata (non-alphabetical order)
ZONE_META = {
    "CAL-01": {
        "name": "Calbuco",
        "legacy": "LL-CALB",
        "region": "Los Lagos",
        "basin": "Reloncavi Sound",
        "cages_2027": 418,
        "cages_draft": 405,
        "buoy_id": "BUOY-REL04",
        "teams": ["BA-LL1", "BA-LL2"],
    },
    "ANC-02": {
        "name": "Ancud",
        "legacy": "LL-ANCU",
        "region": "Los Lagos",
        "basin": "Chacao Channel",
        "cages_2027": 362,
        "cages_draft": 370,
        "buoy_id": "BUOY-CHA07",
        "teams": ["BA-LL2", "BA-LL3"],
    },
    "QUE-03": {
        "name": "Quellon",
        "legacy": "LL-QUEL",
        "region": "Los Lagos",
        "basin": "Corcovado Gulf",
        "cages_2027": 395,
        "cages_draft": 388,
        "buoy_id": "BUOY-COR11",
        "teams": ["BA-LL3", "BA-LL4"],
    },
    "CHA-04": {
        "name": "Chaiten",
        "legacy": "LL-CHAI",
        "region": "Los Lagos",
        "basin": "Renihue Fjord",
        "cages_2027": 446,
        "cages_draft": 430,
        "buoy_id": "BUOY-REN15",
        "teams": ["BA-LL4", "BA-AY1"],
    },
    "MEL-05": {
        "name": "Melinka",
        "legacy": "AY-MELK",
        "region": "Aysen",
        "basin": "Guaitecas Archipelago",
        "cages_2027": 334,
        "cages_draft": 348,
        "buoy_id": "BUOY-GUA19",
        "teams": ["BA-AY1", "BA-AY2"],
    },
    "CIS-06": {
        "name": "Cisnes",
        "legacy": "AY-CISN",
        "region": "Aysen",
        "basin": "Puyuhuapi Channel",
        "cages_2027": 289,
        "cages_draft": 302,
        "buoy_id": "BUOY-PUY23",
        "teams": ["BA-AY2", "BA-AY3"],
    },
    "AYS-07": {
        "name": "Aysen",
        "legacy": "AY-AYSN",
        "region": "Aysen",
        "basin": "Aysen Fjord",
        "cages_2027": 472,
        "cages_draft": 456,
        "buoy_id": "BUOY-AYS28",
        "teams": ["BA-AY3", "BA-AY4"],
    },
}

SENTINEL_META = {
    "SENT-NOR": {
        "name": "Valdivia North Sentinel",
        "legacy": "VP-SNOR",
        "region": "Los Rios",
        "basin": "Corral Bay",
    },
    "SENT-CEN": {
        "name": "Valdivia Central Sentinel",
        "legacy": "VP-SCEN",
        "region": "Los Lagos",
        "basin": "Ancud Gulf",
    },
    "SENT-SUR": {
        "name": "Valdivia South Sentinel",
        "legacy": "VP-SSUR",
        "region": "Aysen",
        "basin": "Moraleda Channel",
    },
}

LEGACY_TO_CANON = {v["legacy"]: k for k, v in ZONE_META.items()}
SENT_LEGACY_TO_CANON = {v["legacy"]: k for k, v in SENTINEL_META.items()}

PEOPLE = {
    "bio_dir": "Rodrigo Fuentes",
    "pathology": "Camila Paredes",
    "audit": "Matias Contreras",
    "stress": "Valentina Rojas",
    "planning": "Ignacio Valenzuela",
}

FILES = {
    "charter_pdf": "CAA_BIO_2027_Reserve_Charter.pdf",
    "minutes_docx": "board_biosecurity_minutes_nov2026.docx",
    "crosswalk": "zone_code_crosswalk.csv",
    "sentinel_pcr": "sentinel_pcr_reference_2024_2026.csv",
    "bioscreen": "cage_bioscreening_2024_2026.csv",
    "roster": "harvest_batch_roster_2024_2026.csv",
    "bioaudit": "visual_bioaudit_log_2024_2026.csv",
    "stress_ledger": "stress_episode_ledger_2024_2026.csv",
    "plan_xlsx": "deployment_plan_2027.xlsx",
    "dist_feed": "feed_conversion_and_pellet_prices_2024_2026.csv",
    "dist_buoys": "fjord_surface_weather_buoys_2024_2026.csv",
    "dist_tariffs": "wellboat_charter_tariff_schedule_2024_2026.xlsx",
}

GOLDEN_CSV = "caa_2027_reserve_allocation.csv"
GOLDEN_XLSX = "caa_2027_biosecurity_reserve_model.xlsx"

# Distinct realistic per-file container stamps (pack <= AS_OF 2027-01-14; golden > AS_OF)
PDF_STAMP = (
    FILES["charter_pdf"],
    PEOPLE["bio_dir"],
    dt.datetime(2026, 11, 19, 10, 14, 22, tzinfo=UTC),
)
# Word timestamps require whole minutes (:00Z)
DOCX_STAMP = (
    FILES["minutes_docx"],
    PEOPLE["bio_dir"],
    PEOPLE["planning"],
    "2026-11-27T14:22:00Z",
    "2026-11-27T17:48:00Z",
)
OFFICE_STAMPS = [
    (
        FILES["plan_xlsx"],
        PEOPLE["planning"],
        PEOPLE["bio_dir"],
        "2026-11-06T09:18:00Z",
        "2026-12-18T16:34:27Z",
    ),
    (
        FILES["dist_tariffs"],
        PEOPLE["stress"],
        PEOPLE["stress"],
        "2026-10-14T11:05:00Z",
        "2026-12-21T13:51:09Z",
    ),
]
GOLDEN_XLSX_STAMP = (
    GOLDEN_XLSX,
    PEOPLE["planning"],
    PEOPLE["bio_dir"],
    "2027-01-15T09:42:00Z",
    "2027-01-16T15:27:43Z",
)
GOLDEN_EXPORTED = {
    GOLDEN_CSV: dt.datetime(2027, 1, 16, 15, 19, 12, tzinfo=UTC),
}

EXPORTED = {
    FILES["crosswalk"]:     dt.datetime(2026, 10, 22, 12, 11, 34, tzinfo=UTC),
    FILES["dist_feed"]:     dt.datetime(2027, 1, 4, 14, 28, 17, tzinfo=UTC),
    FILES["dist_buoys"]:    dt.datetime(2027, 1, 5, 11, 43, 52, tzinfo=UTC),
    FILES["sentinel_pcr"]:  dt.datetime(2027, 1, 6, 15, 9, 41, tzinfo=UTC),
    FILES["bioscreen"]:     dt.datetime(2027, 1, 7, 13, 37, 19, tzinfo=UTC),
    FILES["roster"]:        dt.datetime(2027, 1, 8, 10, 52, 8, tzinfo=UTC),
    FILES["bioaudit"]:      dt.datetime(2027, 1, 9, 16, 14, 29, tzinfo=UTC),
    FILES["stress_ledger"]: dt.datetime(2027, 1, 11, 12, 46, 55, tzinfo=UTC),
}

START_DATE = dt.date(2024, 1, 1)


def day_to_iso(day_idx):
    return (START_DATE + dt.timedelta(days=int(day_idx))).isoformat()
