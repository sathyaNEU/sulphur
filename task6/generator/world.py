#!/usr/bin/env python3
"""task6/generator/world.py (Architecture 17): Single source of truth for
Krakowskie Zaklady Optyki Precyzyjnej S.A. (KZOP, Krakow, Poland, PLN)
2026 precision optical-glass production-line metrology overhaul selection.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import core as CORE  # noqa: E402

SEED = CORE.SEED
ORG = "Krakowskie Zaklady Optyki Precyzyjnej S.A."
ORG_SHORT = "KZOP"
PLAN_YEAR = 2026
ARCHIVE_START = "2023-01-01"
ARCHIVE_END = "2025-12-31"
AS_OF = "2025-12-31"
RATIFIED_DATE = "2025-12-12"
PRELIM_DATE = "2025-10-08"
ZONE = "Europe/Warsaw"

# Authorized Polish personas from guard.py names --geo Poland --seed 61701
PEOPLE = {
    "director": "Sandra Trzmiel",
    "metrology_lead": "Marika Sugier",
    "furnace_lead": "Kazimierz Freitag",
    "grinding_lead": "Eryk Pych",
    "slurry_lead": "Szymon Wiszowaty",
}

LINES = list(CORE.LINES)
LINE_META = CORE.LINE_META
CHAMBERS = CORE.CHAMBERS

W1, W2, W3, W4 = CORE.W1, CORE.W2, CORE.W3, CORE.W4
C1_BIREF = CORE.C1_BIREF
C2_CRACK = CORE.C2_CRACK
C3_WAVE = CORE.C3_WAVE
COMP_MAX = CORE.COMP_MAX

PLAN_K = {ln: CORE.S4_LINE_BG[ln]["plan_k"] for ln in LINES}

# 14 realistic Polish industrial metrology files under task6/target/ across 4 categories (PDF, DOCX, CSV, XLSX)
FILES = {
    "notice_pdf": "kzop_2026_overhaul_notice.pdf",
    "memo_docx": "krakow_metrology_review_minutes_dec2025.docx",
    "biref_csv": "annealing_birefringence_blanks_2023_2025.csv",
    "kiln_seq_csv": "kiln_chamber_run_sequence_2023_2025.csv",
    "kiln_sched_csv": "kiln_campaign_schedule_2026.csv",
    "crack_csv": "grinding_crack_runs_2023_2025.csv",
    "slurry_cert_csv": "slurry_lot_certificates_2023_2025.csv",
    "grind_sched_csv": "grinding_slurry_schedule_2026.csv",
    "wavefront_csv": "wavefront_historian_events_2023_2025.csv",
    "scratch_ep_csv": "polishing_scratch_episodes_2023_2025.csv",
    "particle_csv": "slurry_loop_particle_telemetry_2023_2025.csv",
    "maint_csv": "polishing_maintenance_log_2023_2025.csv",
    "power_csv": "polish_industrial_power_tariffs_2023_2025.csv",
    "cullet_xlsx": "kzop_cullet_and_pad_inventory_2023_2025.xlsx",
}

DISTRACTOR_FILES = [
    FILES["power_csv"],
    FILES["cullet_xlsx"],
]

GOLDEN_FILES = {
    "workbook": "kzop_2026_overhaul_selection_workbook.xlsx",
    "deck": "kzop_2026_metrology_review_briefing.pptx",
}

# Distinct per-file Poland (Europe/Warsaw, CET = UTC+1) business-day timestamps
# Strictly skipping weekends and Polish holidays (Dec 25-26, Jan 1, Jan 6)
# All target pack timestamps <= 2026-01-05 (archive close 2025-12-31, final extract export Jan 2-5 2026)
# Wait: keep all target mtimes <= 2025-12-31 so zero post-as_of dates appear in target!
import datetime as _dt

TARGET_MTIMES = {
    k: _dt.datetime.fromisoformat(v)
    for k, v in {
        FILES["notice_pdf"]:     "2025-12-15T14:22:18+01:00",
        FILES["memo_docx"]:      "2025-12-18T16:40:00+01:00",
        FILES["kiln_sched_csv"]: "2025-12-12T15:11:34+01:00",
        FILES["grind_sched_csv"]:"2025-12-12T15:28:47+01:00",
        FILES["slurry_cert_csv"]:"2025-12-29T10:14:22+01:00",
        FILES["kiln_seq_csv"]:   "2025-12-30T11:32:09+01:00",
        FILES["biref_csv"]:      "2025-12-31T08:45:16+01:00",
        FILES["crack_csv"]:      "2025-12-31T09:18:41+01:00",
        FILES["wavefront_csv"]:  "2025-12-31T10:04:53+01:00",
        FILES["scratch_ep_csv"]: "2025-12-31T11:27:30+01:00",
        FILES["particle_csv"]:   "2025-12-31T12:12:44+01:00",
        FILES["maint_csv"]:      "2025-12-31T13:05:19+01:00",
        FILES["power_csv"]:      "2025-12-22T14:50:12+01:00",
        FILES["cullet_xlsx"]:    "2025-12-23T15:36:48+01:00",
    }.items()
}

# Golden deliverables stamped on distinct Polish business days strictly AFTER as_of (2025-12-31), skipping Jan 1 & Jan 6
GOLDEN_MTIMES = {
    k: _dt.datetime.fromisoformat(v)
    for k, v in {
        GOLDEN_FILES["workbook"]: "2026-01-08T15:42:17+01:00",
        GOLDEN_FILES["deck"]:     "2026-01-09T11:19:44+01:00",
    }.items()
}
