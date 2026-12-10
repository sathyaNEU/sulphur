#!/usr/bin/env python3
"""task6/generator/world.py (Architecture 9): Institutional constants, Kansai wafer fab metadata,
file names, distinct container timestamps, and frozen core.py date reconstruction for
Setouchi Precision Photonics K.K. (SPP).
"""
import datetime as dt
import os
import sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import core  # noqa: E402

ORG = "Setouchi Precision Photonics K.K."
SHORT_ORG = "SPP"
STANDARD_ID = "SPP-QA-2027"
AS_OF = "2027-01-12"
UTC = dt.timezone.utc

LINES = list(core.LINES)  # ["AMA-06", "HIM-04", "KOB-03", "KYO-02", "NAR-07", "OSA-01", "SAK-05"]
SEED = core.SEED          # 60901

LINE_META = {
    "AMA-06": {"city": "Amagasaki", "legacy": "AMA-F", "site": "SITE-AMA", "hub": "KANSAI-SOUTH-LAB"},
    "HIM-04": {"city": "Himeji",    "legacy": "HIM-D", "site": "SITE-HIM", "hub": "KANSAI-SOUTH-LAB"},
    "KOB-03": {"city": "Kobe",      "legacy": "KOB-C", "site": "SITE-KOB", "hub": "KANSAI-NORTH-LAB"},
    "KYO-02": {"city": "Kyoto",     "legacy": "KYT-B", "site": "SITE-KYT", "hub": "KANSAI-NORTH-LAB"},
    "NAR-07": {"city": "Nara",      "legacy": "NAR-G", "site": "SITE-NAR", "hub": "KANSAI-SOUTH-LAB"},
    "OSA-01": {"city": "Osaka",     "legacy": "OSK-A", "site": "SITE-OSK", "hub": "KANSAI-NORTH-LAB"},
    "SAK-05": {"city": "Sakai",     "legacy": "SAK-E", "site": "SITE-SAK", "hub": "KANSAI-SOUTH-LAB"},
}

LEGACY_TO_CANON = {v["legacy"]: k for k, v in LINE_META.items()}
SITE_TO_CANON = {v["site"]: k for k, v in LINE_META.items()}

PEOPLE = {
    "vp_qa": "Kenji Takahashi",
    "metrology": "Haruka Sato",
    "inspection": "Daiki Watanabe",
    "reliability": "Yumi Kobayashi",
    "planning": "Takashi Nakamura",
}

ANALYZERS = [
    (f"ICP-KA{a + 1:02d}", "KANSAI-NORTH-LAB") if a < 7 else (f"ICP-KB{a + 1:02d}", "KANSAI-SOUTH-LAB")
    for a in range(14)
]

TECH_IDS = [
    "MET-104", "MET-118", "MET-129", "MET-142", "MET-156",
    "MET-203", "MET-219", "MET-234", "MET-248", "MET-261",
]

INSP_STATIONS = {
    "AMA-06": ["VQC-AM1", "VQC-AM2", "VQC-AM3"],
    "HIM-04": ["VQC-HM1", "VQC-HM2", "VQC-HM3"],
    "KOB-03": ["VQC-KB1", "VQC-KB2", "VQC-KB3"],
    "KYO-02": ["VQC-KY1", "VQC-KY2", "VQC-KY3"],
    "NAR-07": ["VQC-NR1", "VQC-NR2", "VQC-NR3"],
    "OSA-01": ["VQC-OS1", "VQC-OS2", "VQC-OS3"],
    "SAK-05": ["VQC-SK1", "VQC-SK2", "VQC-SK3"],
}

FILES = {
    "standard_pdf": "SPP-QA-2027_Line_Qualification_Standard.pdf",
    "closeout_docx": "Q4_2026_Pre_Audit_Closeout_Summary.docx",
    "assays": "lot_assay_readings_2024_2026.csv",
    "cal_log": "analyzer_calibration_log_2024_2026.csv",
    "roster": "production_batch_roster_2024_2026.csv",
    "visual_qc": "visual_qc_inspections_2024_2026.csv",
    "burnin_daily": "daily_burnin_faults_2024_2026.csv",
    "load_hourly": "hourly_line_load_2024_2026.csv",
    "ambient_hourly": "hourly_ambient_temp_2024_2026.csv",
    "prod_plan": "production_plan_2027.xlsx",
    "schedules": "operating_schedules_2027.xlsx",
    "ref_ambient": "reference_ambient_2027.csv",
    "crosswalk": "line_code_crosswalk.csv",
    "dist_spend": "cleanroom_consumables_spend_2024_2026.csv",
    "dist_training": "operator_training_certifications_2026.csv",
}

GOLDEN_FILE = "spp_2027_line_qualification.xlsx"

# Distinct realistic per-file timestamps (all pack exports strictly <= AS_OF 2027-01-12)
PDF_STAMP = ("SPP-QA-2027_Line_Qualification_Standard.pdf", PEOPLE["vp_qa"], dt.datetime(2026, 11, 18, 9, 24, 15, tzinfo=UTC))
DOCX_STAMP = (
    FILES["closeout_docx"], PEOPLE["vp_qa"], PEOPLE["vp_qa"],
    "2027-01-08T08:14:00Z", "2027-01-08T11:37:00Z",
)
OFFICE_STAMPS = [
    (FILES["prod_plan"], PEOPLE["planning"], PEOPLE["planning"], "2026-11-04T07:45:00Z", "2026-12-19T14:28:11Z"),
    (FILES["schedules"], PEOPLE["reliability"], PEOPLE["planning"], "2026-11-11T09:12:00Z", "2026-12-22T16:09:44Z"),
]
GOLDEN_STAMP = (
    GOLDEN_FILE, PEOPLE["vp_qa"], PEOPLE["planning"],
    "2027-01-13T10:18:00Z", "2027-01-14T16:42:19Z",
)

EXPORTED = {
    FILES["crosswalk"]:      dt.datetime(2026, 10, 29, 6, 15, 10, tzinfo=UTC),
    FILES["ref_ambient"]:    dt.datetime(2026, 11, 26, 7, 42, 33, tzinfo=UTC),
    FILES["dist_training"]:  dt.datetime(2027, 1, 4, 8, 19, 47, tzinfo=UTC),
    FILES["dist_spend"]:     dt.datetime(2027, 1, 5, 10, 5, 22, tzinfo=UTC),
    FILES["cal_log"]:        dt.datetime(2027, 1, 6, 9, 31, 14, tzinfo=UTC),
    FILES["assays"]:         dt.datetime(2027, 1, 7, 11, 48, 52, tzinfo=UTC),
    FILES["roster"]:         dt.datetime(2027, 1, 8, 6, 53, 29, tzinfo=UTC),
    FILES["visual_qc"]:      dt.datetime(2027, 1, 9, 8, 12, 41, tzinfo=UTC),
    FILES["burnin_daily"]:   dt.datetime(2027, 1, 10, 7, 26, 18, tzinfo=UTC),
    FILES["load_hourly"]:    dt.datetime(2027, 1, 11, 5, 44, 36, tzinfo=UTC),
    FILES["ambient_hourly"]: dt.datetime(2027, 1, 11, 13, 17, 5, tzinfo=UTC),
}

START_DATE = dt.date(2024, 1, 1)


def day_to_iso(day_idx):
    return (START_DATE + dt.timedelta(days=int(day_idx))).isoformat()


def reconstruct_step1_epoch_bounds():
    """Replay the opening 14-analyzer epoch boundary loop on a fresh SEED+1 RNG
    so epoch_starts and read_day match core.simulate_step1 bit-for-bit without editing core.py.
    """
    rng = np.random.default_rng(SEED + 1)
    n_analyzers = 14
    n_days = 1096
    epoch_starts = []
    epoch_analyzer = []
    anl_epoch_bounds = []
    for a in range(n_analyzers):
        bounds = [0]
        cur = int(rng.integers(10, 24))
        while cur < n_days:
            bounds.append(cur)
            cur += int(rng.integers(16, 28))
        anl_epoch_bounds.append(np.array(bounds, dtype=int))
        for b in bounds:
            epoch_starts.append(b)
            epoch_analyzer.append(a)
    return np.array(epoch_starts, dtype=int), np.array(epoch_analyzer, dtype=int), anl_epoch_bounds
