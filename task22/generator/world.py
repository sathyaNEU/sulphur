#!/usr/bin/env python3
"""task22/generator/world.py (Architecture 6): Institutional constants, Croatian electricity
distribution metadata, file names, distinct container timestamps, and frozen core.py references
for Sjeverojadranska Distribucija d.o.o. (SJD).
"""
import datetime as dt
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import core  # noqa: E402

ORG = "Sjeverojadranska Distribucija d.o.o."
SHORT_ORG = "SJD"
PROCEDURE_ID = "LC-27"
ORDER_ID = "NN-2024/118"
AS_OF = "2027-01-12"
UTC = dt.timezone.utc

SEED = core.SEED  # 22601
DIST = list(core.DIST)  # ["Karlovac", "Pula", "Rijeka", "Sisak", "Varazdin", "Zadar"]
LOT = float(core.LOT)  # 4.38 GWh

# Premise classes for Line A (matches core.A_CLS order: flat, house, small business)
PREMISE_CLASSES = ["flat", "house", "small_business"]

# Connection classes for Line B (matches core.B_Q order: 6.0, 14.0, 32.0 MWh/yr)
CONN_CLASSES = [
    ("single_phase_lv", "Single-phase LV (up to 11.04 kW)", 6.0),
    ("three_phase_lv", "Three-phase LV (11.05 to 34.50 kW)", 14.0),
    ("commercial_ct_lv", "CT-metered LV (above 34.50 kW)", 32.0),
]

# Lamp classes for Line C (matches core.C_KW order: 0.083, 0.116, 0.172, 0.283 kW)
LAMP_CLASSES = [
    ("HPS-70", 70, 83),
    ("HPS-100", 100, 116),
    ("HPS-150", 150, 172),
    ("HPS-250", 250, 283),
]

# Operational metadata by supply district
DIST_META = {
    "Karlovac": {
        "code": "KAR",
        "county": "Karlovac",
        "depot": "Karlovac-Dubovac",
        "legacy_pfx": "BLKA",
        "billing_zone": "Z-KA",
        "ra_crews": ["RA-KA01", "RA-KA02", "RA-KA03", "RA-KA04"],
        "pl_crews": ["PL-KA01", "PL-KA02", "PL-KA03"],
        "substation_count": 32,
        "fleet_vehicles": 28,
    },
    "Pula": {
        "code": "PUL",
        "county": "Istria",
        "depot": "Pula-Valmade",
        "legacy_pfx": "BLPU",
        "billing_zone": "Z-PU",
        "ra_crews": ["RA-PU01", "RA-PU02", "RA-PU03", "RA-PU04"],
        "pl_crews": ["PL-PU01", "PL-PU02", "PL-PU03", "PL-PU04"],
        "substation_count": 46,
        "fleet_vehicles": 39,
    },
    "Rijeka": {
        "code": "RIJ",
        "county": "Primorje-Gorski Kotar",
        "depot": "Rijeka-Skurinje",
        "legacy_pfx": "BLRI",
        "billing_zone": "Z-RI",
        "ra_crews": ["RA-RI01", "RA-RI02", "RA-RI03", "RA-RI04", "RA-RI05", "RA-RI06"],
        "pl_crews": ["PL-RI01", "PL-RI02", "PL-RI03", "PL-RI04", "PL-RI05"],
        "substation_count": 58,
        "fleet_vehicles": 51,
    },
    "Sisak": {
        "code": "SIS",
        "county": "Sisak-Moslavina",
        "depot": "Sisak-Caprag",
        "legacy_pfx": "BLSI",
        "billing_zone": "Z-SI",
        "ra_crews": ["RA-SI01", "RA-SI02", "RA-SI03"],
        "pl_crews": ["PL-SI01", "PL-SI02", "PL-SI03"],
        "substation_count": 29,
        "fleet_vehicles": 25,
    },
    "Varazdin": {
        "code": "VAR",
        "county": "Varazdin",
        "depot": "Varazdin-Brezje",
        "legacy_pfx": "BLVA",
        "billing_zone": "Z-VA",
        "ra_crews": ["RA-VA01", "RA-VA02", "RA-VA03", "RA-VA04", "RA-VA05"],
        "pl_crews": ["PL-VA01", "PL-VA02", "PL-VA03", "PL-VA04"],
        "substation_count": 41,
        "fleet_vehicles": 34,
    },
    "Zadar": {
        "code": "ZAD",
        "county": "Zadar",
        "depot": "Zadar-Gazenica",
        "legacy_pfx": "BLZD",
        "billing_zone": "Z-ZD",
        "ra_crews": ["RA-ZD01", "RA-ZD02", "RA-ZD03", "RA-ZD04"],
        "pl_crews": ["PL-ZD01", "PL-ZD02", "PL-ZD03", "PL-ZD04"],
        "substation_count": 44,
        "fleet_vehicles": 37,
    },
}

# Personas drawn via guard.py names --geo Croatia --seed 22601 (exact DESIGN_NOTE names)
PEOPLE = {
    "procurement": "Zvonko Krpan",
    "revenue": "Rozalija Puljiz",
    "lighting": "Darko Stupalo",
    "accounts": "Danica Hren",
    "regulator": "Energy Market Oversight Directorate",
}

# All 16 files specified in DESIGN_NOTE.md Build brief
FILES = {
    "spells": "no_contract_spells_2023_2026.csv",
    "ledger": "inspection_ledger_2024_2026.csv",
    "watchlist": "watch_list_2026_12.csv",
    "visits": "lighting_visit_log_2021_2026.csv",
    "lanterns": "lantern_register.csv",
    "rota": "maintenance_rota.csv",
    "led_plan": "led_conversion_plan_2027.xlsx",
    "fs_plan_pdf": "field_services_plan_2027.pdf",
    "lc27_pdf": "loss_cover_procedure_LC-27.pdf",
    "order_pdf": "order_assessed_unauthorised_consumption.pdf",
    "lit_table": "lighting_up_table_2027.csv",
    "crosswalk": "supply_id_crosswalk_2024.csv",
    "rounds": "disconnection_rounds_2023_2026.csv",
    "dist_tx": "transformer_loading_2026.csv",
    "dist_cc": "contact_centre_contacts_2026.csv",
    "dist_fleet": "fleet_mileage_2026.xlsx",
}

GOLDEN_CSV = "commercial_loss_cover_2027.csv"
GOLDEN_XLSX = "sjd_2027_commercial_loss_cover.xlsx"

# Distinct container timestamps (all pack stamps <= AS_OF 2027-01-12; all after LO 24.2 release 2024-01-31)
PDF_STAMPS = {
    "order_pdf": (
        FILES["order_pdf"],
        PEOPLE["regulator"],
        dt.datetime(2024, 9, 18, 10, 22, 14, tzinfo=UTC),
        dt.datetime(2024, 9, 18, 10, 22, 14, tzinfo=UTC),
    ),
    "lc27_pdf": (
        FILES["lc27_pdf"],
        PEOPLE["procurement"],
        dt.datetime(2026, 11, 18, 14, 7, 36, tzinfo=UTC),
        dt.datetime(2026, 11, 18, 14, 7, 36, tzinfo=UTC),
    ),
    "fs_plan_pdf": (
        FILES["fs_plan_pdf"],
        PEOPLE["revenue"],
        dt.datetime(2026, 12, 3, 16, 41, 19, tzinfo=UTC),
        dt.datetime(2026, 12, 3, 16, 41, 19, tzinfo=UTC),
    ),
}

OFFICE_STAMPS = [
    (
        FILES["led_plan"],
        PEOPLE["lighting"],
        PEOPLE["lighting"],
        "2026-11-12T09:14:00Z",
        "2026-12-09T15:28:42Z",
    ),
    (
        FILES["dist_fleet"],
        "Fleet Services",
        "Fleet Services",
        "2026-12-28T08:33:00Z",
        "2027-01-05T11:46:18Z",
    ),
]

# Distinct CSV export mtimes (all <= AS_OF 2027-01-12; none coinciding with container saves)
EXPORTED = {
    FILES["crosswalk"]:  dt.datetime(2024, 7, 4, 13, 18, 22, tzinfo=UTC),
    FILES["lit_table"]:  dt.datetime(2026, 10, 15, 9, 44, 10, tzinfo=UTC),
    FILES["rota"]:       dt.datetime(2026, 11, 25, 11, 12, 54, tzinfo=UTC),
    FILES["lanterns"]:   dt.datetime(2026, 12, 30, 15, 29, 4, tzinfo=UTC),
    FILES["watchlist"]:  dt.datetime(2026, 12, 31, 17, 5, 38, tzinfo=UTC),
    FILES["dist_tx"]:    dt.datetime(2027, 1, 4, 10, 31, 46, tzinfo=UTC),
    FILES["dist_cc"]:    dt.datetime(2027, 1, 6, 14, 19, 12, tzinfo=UTC),
    FILES["rounds"]:     dt.datetime(2027, 1, 7, 9, 53, 28, tzinfo=UTC),
    FILES["spells"]:     dt.datetime(2027, 1, 8, 16, 8, 44, tzinfo=UTC),
    FILES["ledger"]:     dt.datetime(2027, 1, 9, 13, 42, 16, tzinfo=UTC),
    FILES["visits"]:     dt.datetime(2027, 1, 11, 11, 24, 52, tzinfo=UTC),
}

# Golden timestamps (strictly after AS_OF 2027-01-12, distinct)
GOLDEN_XLSX_STAMP = (
    GOLDEN_XLSX,
    PEOPLE["procurement"],
    PEOPLE["procurement"],
    "2027-01-14T10:18:00Z",
    "2027-01-15T16:37:24Z",
)
GOLDEN_EXPORTED = {
    GOLDEN_CSV: dt.datetime(2027, 1, 15, 16, 22, 10, tzinfo=UTC),
}

BASE_DATE = dt.date(2023, 1, 1)


def day_to_date(day_idx):
    return BASE_DATE + dt.timedelta(days=int(day_idx))


def day_to_iso(day_idx):
    return (BASE_DATE + dt.timedelta(days=int(day_idx))).isoformat()


def day_to_hr(day_idx):
    d = BASE_DATE + dt.timedelta(days=int(day_idx))
    return f"{d.day:02d}.{d.month:02d}.{d.year:04d}"
