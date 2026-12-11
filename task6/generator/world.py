#!/usr/bin/env python3
"""task6/generator/world.py (Architecture 11): Institutional constants, Italian regional
aerospace MRO metadata, file names, distinct container timestamps, and frozen core.py
references for Veltro AeroPropulsion S.p.A. (VAP).
"""
import datetime as dt
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import core  # noqa: E402

ORG = "Veltro AeroPropulsion S.p.A."
SHORT_ORG = "VAP"
STANDARD_ID = "VAP-WRP-2027"
AS_OF = "2027-01-14"
UTC = dt.timezone.utc

SEED = core.SEED  # 61101
FLEETS = list(core.FLEETS)  # ["TOR-01", "MXP-02", "VCE-03", "BLQ-04", "GOA-05", "VRN-06", "TRS-07"]
FLEET_NAMES = dict(core.FLEET_NAMES)
S1_REGIMES = list(core.S1_REGIMES)  # ["STANDARD_CRUISE", "HIGH_THERMAL_CYCLE"]
S1_STATES = list(core.S1_STATES)    # ["INTACT", "COATING_SPALL", "SUBSURFACE_CRACK"]
MODULE_CLASSES = ["LP_COMPRESSOR_STD", "HP_TURBINE_HOT"]
EXIT_OUTCOMES = ["LINE_CLEARED", "HEAVY_OVERHAUL", "OEM_LEASE_SWAP", "OPEN_AT_FREEZE"]

# West-to-east Northern and Central Italian operator fleet metadata (non-alphabetical order)
FLEET_META = {
    "TOR-01": {
        "name": "Torino",
        "legacy": "IT-TORI",
        "region": "Piemonte",
        "hub_icao": "LIMF",
        "engines_2027": 164,
        "engines_draft": 158,
        "bays": ["TOR-B1", "TOR-B2"],
    },
    "MXP-02": {
        "name": "Milano-Malpensa",
        "legacy": "IT-MALP",
        "region": "Lombardia",
        "hub_icao": "LIMC",
        "engines_2027": 248,
        "engines_draft": 240,
        "bays": ["MXP-B1", "MXP-B2", "MXP-B3"],
    },
    "VCE-03": {
        "name": "Venezia",
        "legacy": "IT-VENE",
        "region": "Veneto",
        "hub_icao": "LIPZ",
        "engines_2027": 192,
        "engines_draft": 186,
        "bays": ["VCE-B1", "VCE-B2"],
    },
    "BLQ-04": {
        "name": "Bologna",
        "legacy": "IT-BOLO",
        "region": "Emilia-Romagna",
        "hub_icao": "LIPE",
        "engines_2027": 215,
        "engines_draft": 224,
        "bays": ["BLQ-B1", "BLQ-B2"],
    },
    "GOA-05": {
        "name": "Genova",
        "legacy": "IT-GENO",
        "region": "Liguria",
        "hub_icao": "LIMJ",
        "engines_2027": 138,
        "engines_draft": 145,
        "bays": ["GOA-B1", "GOA-B2"],
    },
    "VRN-06": {
        "name": "Verona",
        "legacy": "IT-VERO",
        "region": "Veneto",
        "hub_icao": "LIPX",
        "engines_2027": 151,
        "engines_draft": 146,
        "bays": ["VRN-B1", "VRN-B2"],
    },
    "TRS-07": {
        "name": "Trieste",
        "legacy": "IT-TRIE",
        "region": "Friuli-Venezia Giulia",
        "hub_icao": "LIPQ",
        "engines_2027": 176,
        "engines_draft": 168,
        "bays": ["TRS-B1", "TRS-B2"],
    },
}

CELL_META = {
    "CELL-ALP": {
        "name": "Alpine Engine Metallurgy Lab",
        "legacy": "OEM-ALPN",
        "region": "Trentino-Alto Adige",
        "city": "Bolzano",
    },
    "CELL-PAD": {
        "name": "Padana Rotor Teardown Cell",
        "legacy": "OEM-PADA",
        "region": "Emilia-Romagna",
        "city": "Modena",
    },
    "CELL-ADR": {
        "name": "Adriatic Hot-Section Lab",
        "legacy": "OEM-ADRI",
        "region": "Marche",
        "city": "Ancona",
    },
}

LEGACY_TO_CANON = {v["legacy"]: k for k, v in FLEET_META.items()}
CELL_LEGACY_TO_CANON = {v["legacy"]: k for k, v in CELL_META.items()}

PEOPLE = {
    "rel_dir": "Ornella Iannucci",
    "ndi": "Virgilio Gravina",
    "borescope": "Livio Trombetta",
    "aog": "Pierluigi Rosselli",
    "planning": "Giulietta Ficino",
}

FILES = {
    "charter_pdf": "VAP_WRP_2027_Charter.pdf",
    "minutes_docx": "board_warranty_committee_minutes_nov2026.docx",
    "crosswalk": "fleet_code_crosswalk.csv",
    "oem_ref": "oem_teardown_reference_2024_2026.csv",
    "ndi_comm": "blade_ndi_telemetry_2024_2026.csv",
    "work_orders": "borescope_work_orders_2024_2026.csv",
    "audit_results": "borescope_audit_results_2024_2026.csv",
    "aog_ledger": "aog_fault_resolution_2024_2026.csv",
    "plan_xlsx": "fleet_operating_plan_2027.xlsx",
    "dist_fuel": "jet_fuel_and_lubricant_index_2024_2026.csv",
    "dist_weather": "regional_airfield_weather_2024_2026.csv",
    "dist_haulage": "spare_engine_transport_tariffs_2024_2026.xlsx",
}

GOLDEN_CSV = "vap_2027_reserve_allocation.csv"
GOLDEN_XLSX = "vap_2027_warranty_reserve_model.xlsx"

# Distinct realistic per-file container stamps (pack <= AS_OF 2027-01-14; golden > AS_OF)
PDF_STAMP = (
    FILES["charter_pdf"],
    PEOPLE["rel_dir"],
    dt.datetime(2026, 11, 17, 9, 28, 14, tzinfo=UTC),
)
# Word timestamps require whole minutes (:00Z)
DOCX_STAMP = (
    FILES["minutes_docx"],
    PEOPLE["rel_dir"],
    PEOPLE["planning"],
    "2026-11-25T15:10:00Z",
    "2026-11-25T18:34:00Z",
)
OFFICE_STAMPS = [
    (
        FILES["plan_xlsx"],
        PEOPLE["planning"],
        PEOPLE["rel_dir"],
        "2026-11-04T08:42:00Z",
        "2026-12-17T14:19:33Z",
    ),
    (
        FILES["dist_haulage"],
        PEOPLE["aog"],
        PEOPLE["aog"],
        "2026-10-12T10:15:00Z",
        "2026-12-22T11:47:18Z",
    ),
]
GOLDEN_XLSX_STAMP = (
    GOLDEN_XLSX,
    PEOPLE["planning"],
    PEOPLE["rel_dir"],
    "2027-01-15T10:18:00Z",
    "2027-01-16T16:12:37Z",
)
GOLDEN_EXPORTED = {
    GOLDEN_CSV: dt.datetime(2027, 1, 16, 16, 4, 21, tzinfo=UTC),
}

EXPORTED = {
    FILES["crosswalk"]:     dt.datetime(2026, 10, 19, 11, 24, 18, tzinfo=UTC),
    FILES["dist_fuel"]:     dt.datetime(2027, 1, 3, 13, 41, 29, tzinfo=UTC),
    FILES["dist_weather"]:  dt.datetime(2027, 1, 4, 10, 19, 44, tzinfo=UTC),
    FILES["oem_ref"]:       dt.datetime(2027, 1, 5, 14, 52, 11, tzinfo=UTC),
    FILES["ndi_comm"]:      dt.datetime(2027, 1, 6, 16, 23, 47, tzinfo=UTC),
    FILES["work_orders"]:   dt.datetime(2027, 1, 7, 11, 38, 15, tzinfo=UTC),
    FILES["audit_results"]: dt.datetime(2027, 1, 8, 15, 7, 36, tzinfo=UTC),
    FILES["aog_ledger"]:    dt.datetime(2027, 1, 10, 12, 54, 9, tzinfo=UTC),
}

START_DATE = dt.date(2024, 1, 1)


def day_to_iso(day_idx):
    return (START_DATE + dt.timedelta(days=int(day_idx))).isoformat()
