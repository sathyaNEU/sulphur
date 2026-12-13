#!/usr/bin/env python3
"""task6/generator/world.py -- Architecture 19 world metadata (Vasteras Keramik och Fiber AB, Sweden)."""

ORG = "Vasteras Keramik och Fiber AB"
ORG_SHORT = "VKF"
STANDARD_CODE = "VKF-TQ-2027"
GEOGRAPHY = "Sweden (Vasteras, Linkoping, and Karlstad)"
CURRENCY = "SEK"
ZONE = "Europe/Stockholm"
PLAN_YEAR = 2027
AS_OF = "2026-12-31"
ARCHIVE_START = "2025-01-01"
ARCHIVE_END = "2026-12-31"

# Approved fresh Swedish personas drawn via guard.py names --geo Sweden --seed 61901
PEOPLE = {
    "director": "Karl Andersson",
    "petrography": "Frida Martinsson",
    "endurance": "Patrik Frisk",
    "optical_seam": "Lars Nilsson",
    "qa_reviewer": "Arne Larsson",
    "planning": "Rune Johansson",
}

CANDIDATES = (
    "Alumina-Dense",
    "Zirconia-Core",
    "Silicon-Nitride",
    "Mullite-Fiber",
    "Spinel-Matrix",
)
REF_LOT = "Corundum-Ref-2025"

FORMULATION_META = {
    "Alumina-Dense":   {"site": "Vasteras Plant A", "matrix_family": "Al2O3-99.5 sintered", "kiln_line": "K-1"},
    "Zirconia-Core":   {"site": "Vasteras Plant B", "matrix_family": "ZrO2-Y2O3 stabilized", "kiln_line": "K-2"},
    "Silicon-Nitride": {"site": "Linkoping Works",  "matrix_family": "Si3N4-hot-pressed",   "kiln_line": "K-3"},
    "Mullite-Fiber":   {"site": "Karlstad Works",   "matrix_family": "3Al2O3-2SiO2 fiber",  "kiln_line": "K-4"},
    "Spinel-Matrix":   {"site": "Linkoping Works",  "matrix_family": "MgAl2O4 composite",   "kiln_line": "K-5"},
    "Corundum-Ref-2025": {"site": "Vasteras Central Lab", "matrix_family": "Al2O3-99.8 reference", "kiln_line": "K-REF"},
}

FILES = {
    "spec_pdf": "VKF_TQ_2027_Qualification_Standard.pdf",
    "circular_docx": "materials_qualification_circular_dec2026.docx",
    "spec_json": "qualification_spec_2027.json",
    "sqlite_db": "metrology_register.sqlite",
    "microscopy_csv": "thin_section_microscopy_2026.csv",
    "busbar_csv": "busbar_rack_trip_log_2026.csv",
    "seam_tsv": "seam_optical_scans_2026.tsv",
    "seam_strips_csv": "seam_extrusion_strips_2026.csv",
    "tariff_xlsx": "kiln_sintering_energy_tariff_2026.xlsx",
    "powder_json": "raw_powder_batch_assay_certs_2026.json",
    "accred_txt": "iso_17025_lab_accreditation_schedule.txt",
}

DISTRACTOR_FILES = (
    FILES["tariff_xlsx"],
    FILES["powder_json"],
    FILES["accred_txt"],
)

GOLDEN_FILES = {
    "summary_csv": "vasteras_2027_qualification_summary.csv",
    "audit_xlsx": "vasteras_2027_reliability_audit.xlsx",
}

# Distinct per-file timestamps (no two files share a stamp; all <= 2026-12-31 in Europe/Stockholm)
STAMPS = {
    FILES["spec_pdf"]:          "2026-12-15T09:14:22",
    FILES["circular_docx"]:     "2026-12-18T14:27:08",
    FILES["spec_json"]:         "2026-12-15T16:41:35",
    FILES["sqlite_db"]:         "2026-12-31T11:08:44",
    FILES["microscopy_csv"]:    "2026-12-31T13:22:19",
    FILES["busbar_csv"]:        "2026-12-31T14:46:51",
    FILES["seam_tsv"]:          "2026-12-31T15:19:03",
    FILES["seam_strips_csv"]:   "2026-12-31T15:24:37",
    FILES["tariff_xlsx"]:       "2026-12-22T10:05:14",
    FILES["powder_json"]:       "2026-12-20T12:38:29",
    FILES["accred_txt"]:        "2026-12-19T08:52:46",
    GOLDEN_FILES["summary_csv"]: "2026-12-31T17:12:09",
    GOLDEN_FILES["audit_xlsx"]:  "2026-12-31T17:28:41",
}

# Embedded container timestamps (all <= 2026-12-31, distinct per file, Europe/Stockholm +01:00 in December)
import datetime as _dt
from zoneinfo import ZoneInfo as _ZoneInfo

_TZ = _ZoneInfo(ZONE)
SPEC_CREATED = _dt.datetime(2026, 12, 15, 8, 40, 12, tzinfo=_TZ)
SPEC_MODIFIED = _dt.datetime(2026, 12, 15, 9, 14, 22, tzinfo=_TZ)
CIRCULAR_CREATED_UTC = "2026-12-18T12:55:00Z"
CIRCULAR_MODIFIED_UTC = "2026-12-18T13:27:00Z"
TARIFF_CREATED_UTC = "2026-12-22T08:42:00Z"
TARIFF_MODIFIED_UTC = "2026-12-22T09:05:00Z"
AUDIT_CREATED_UTC = "2026-12-31T16:10:00Z"
AUDIT_MODIFIED_UTC = "2026-12-31T16:28:00Z"

TARGET_MTIMES = {
    fn: _dt.datetime.fromisoformat(ts).replace(tzinfo=_TZ)
    for fn, ts in STAMPS.items()
    if fn in FILES.values()
}
GOLDEN_MTIMES = {
    fn: _dt.datetime.fromisoformat(ts).replace(tzinfo=_TZ)
    for fn, ts in STAMPS.items()
    if fn in GOLDEN_FILES.values()
}

