#!/usr/bin/env python3
"""task6/generator/metadata.py (Architecture 19): Emit task6/metadata.json outside target/
with source, pull date, license, distractor_files, as_of, stated_inputs, and field_terms
(zero statistical method names, generator seeds, or graded figures).
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import world as WD  # noqa: E402


def write_metadata():
    meta = {
        "task": "task6",
        "architecture": 19,
        "organization": WD.ORG,
        "geography": WD.GEOGRAPHY,
        "currency": WD.CURRENCY,
        "plan_year": WD.PLAN_YEAR,
        "as_of": WD.AS_OF,
        "archive_window": f"{WD.ARCHIVE_START} to {WD.ARCHIVE_END}",
        "decision_summary": (
            "Determine how many of Vasteras Keramik och Fiber AB's five candidate 2027 ceramic "
            "insulator formulations clear the 70.0% type-qualification survival floor, and name "
            "which formulations qualify."
        ),
        "deliverables": list(WD.GOLDEN_FILES.values()),
        "distractor_files": list(WD.DISTRACTOR_FILES),
        "stated_inputs": [
            "0.700", "70.0", "60.0", "400.0", "45.0", "0.095", "95.0",
            "35.0", "15.0", "12000", "12,000", "12.0", "4", "2", "6",
            "0.650", "0.325", "0.640", "0.320", "1.0", "60",
            "2025", "2026", "2027",
        ],
        "field_terms": [
            "ceramic insulator",
            "thin section",
            "internal pore",
            "bushing endurance",
            "busbar rack",
            "micro-delamination",
            "termination collar",
            "type qualification",
            "survival floor",
        ],
        "sources": [
            {
                "file": WD.FILES["spec_pdf"],
                "category": "governing_document",
                "source": f"Simulated {WD.ORG} type-qualification standard ({WD.STANDARD_CODE})",
                "pull_date": "2026-12-15",
                "license": "Simulated benchmark asset (CC0-1.0 for evaluation)",
            },
            {
                "file": WD.FILES["circular_docx"],
                "category": "narrative_memo",
                "source": f"Simulated {WD.ORG} Vasteras materials qualification circular (VKF-LAB-2026-12)",
                "pull_date": "2026-12-18",
                "license": "Simulated benchmark asset (CC0-1.0 for evaluation)",
            },
            {
                "file": WD.FILES["spec_json"],
                "category": "specification_schedule",
                "source": f"Simulated {WD.ORG} 2027 qualification specification JSON (provisional and ratified revisions)",
                "pull_date": "2026-12-15",
                "license": "Simulated benchmark asset (CC0-1.0 for evaluation)",
            },
            {
                "file": WD.FILES["sqlite_db"],
                "category": "database",
                "source": f"Simulated {WD.ORG} optical objective, wafer prep, PLC controller, and endurance bench SQLite register",
                "pull_date": "2026-12-31",
                "license": "Simulated benchmark asset (CC0-1.0 for evaluation)",
            },
            {
                "file": WD.FILES["microscopy_csv"],
                "category": "petrography_log",
                "source": f"Simulated {WD.ORG} transmitted-light thin-section wafer micrograph pore export (2025-2026)",
                "pull_date": "2026-12-31",
                "license": "Simulated benchmark asset (CC0-1.0 for evaluation)",
            },
            {
                "file": WD.FILES["busbar_csv"],
                "category": "endurance_log",
                "source": f"Simulated {WD.ORG} high-voltage parallel busbar endurance rack trip log (2025-2026)",
                "pull_date": "2026-12-31",
                "license": "Simulated benchmark asset (CC0-1.0 for evaluation)",
            },
            {
                "file": WD.FILES["seam_tsv"],
                "category": "optical_scan_log",
                "source": f"Simulated {WD.ORG} continuous 1D optical sheath-seam line-scan zone log (2025-2026)",
                "pull_date": "2026-12-31",
                "license": "Simulated benchmark asset (CC0-1.0 for evaluation)",
            },
            {
                "file": WD.FILES["seam_strips_csv"],
                "category": "extrusion_strip_log",
                "source": f"Simulated {WD.ORG} extruded sheath scan strip log (2025-2026)",
                "pull_date": "2026-12-31",
                "license": "Simulated benchmark asset (CC0-1.0 for evaluation)",
            },
            {
                "file": WD.FILES["tariff_xlsx"],
                "category": "auxiliary_commercial",
                "source": "Simulated Nord Pool SE3 furnace sintering electricity spot schedule (2026)",
                "pull_date": "2026-12-22",
                "license": "Simulated benchmark asset (CC0-1.0 for evaluation)",
            },
            {
                "file": WD.FILES["powder_json"],
                "category": "auxiliary_procurement",
                "source": "Simulated European ceramic oxide raw powder EN 10204 Type 3.1 purity certificates (2026)",
                "pull_date": "2026-12-20",
                "license": "Simulated benchmark asset (CC0-1.0 for evaluation)",
            },
            {
                "file": WD.FILES["accred_txt"],
                "category": "auxiliary_compliance",
                "source": f"Simulated {WD.ORG} SWEDAC ISO/IEC 17025 lab accreditation audit calendar (2026)",
                "pull_date": "2026-12-19",
                "license": "Simulated benchmark asset (CC0-1.0 for evaluation)",
            },
        ],
    }
    out_path = os.path.join(TASK_DIR, "metadata.json")
    with open(out_path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(meta, f, indent=2)
        f.write("\n")
    print(f"Wrote {out_path} ({os.path.getsize(out_path):,} bytes)")
    return out_path


if __name__ == "__main__":
    write_metadata()
