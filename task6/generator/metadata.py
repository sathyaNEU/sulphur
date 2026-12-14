#!/usr/bin/env python3
"""task6/generator/metadata.py (Architecture 21): Emit task6/metadata.json outside target/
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
        "architecture": 21,
        "organization": WD.ORG,
        "geography": WD.GEOGRAPHY,
        "currency": WD.CURRENCY,
        "plan_year": WD.PLAN_YEAR,
        "as_of": WD.AS_OF,
        "archive_window": f"{WD.ARCHIVE_START} to {WD.ARCHIVE_END}",
        "decision_summary": (
            "Determine where Rijnveld Datatechniek B.V.'s three Vortex-ML v4.0 release modules "
            "land against the EUR 4.50 million annual SLA risk ceiling for 2027 production "
            "deployment versus shadow hold at Hub-Maasvlakte."
        ),
        "deliverables": list(WD.GOLDEN_FILES.values()),
        "distractor_files": list(WD.DISTRACTOR_FILES),
        "stated_inputs": [
            "4.50", "1.80", "38.0", "40.0", "30", "1,000,000", "1000000",
            "160000", "160,000", "195000", "195,000", "172000", "172,000",
            "1.28", "0.80", "0.85", "1.22", "1.0",
            "40000", "40,000", "9000", "9,000", "20000", "20,000",
            "4500", "4,500", "24000", "24,000", "3000", "3,000", "1500", "1,500",
            "10", "6", "12", "5", "3",
            "2024", "2025", "2026", "2027",
        ],
        "field_terms": [
            "Vortex-ML",
            "Hub-Maasvlakte",
            "release certification",
            "SLA risk ceiling",
            "shadow mode",
            "overload score",
            "throttle dial",
            "belt speed",
            "priority bypass",
            "peak escalation",
            "feeder queue",
            "manual annex",
            "sensor firmware",
        ],
        "sources": [
            {
                "file": WD.FILES["spec_pdf"],
                "category": "governing_document",
                "source": f"Simulated {WD.ORG} production release governance standard ({WD.STANDARD_CODE})",
                "pull_date": "2026-12-14",
                "license": "Simulated benchmark asset (CC0-1.0 for evaluation)",
            },
            {
                "file": WD.FILES["memo_docx"],
                "category": "narrative_memo",
                "source": f"Simulated {WD.ORG} Eindhoven/Rotterdam engineering handoff memorandum (Dec 2026)",
                "pull_date": "2026-12-18",
                "license": "Simulated benchmark asset (CC0-1.0 for evaluation)",
            },
            {
                "file": WD.FILES["params_xlsx"],
                "category": "governance_parameters",
                "source": f"Simulated {WD.ORG} 2027 release parameter workbook (RATIFIED_2027 and provisional draft)",
                "pull_date": "2026-12-14",
                "license": "Simulated benchmark asset (CC0-1.0 for evaluation)",
            },
            {
                "file": WD.FILES["cal_sqlite"],
                "category": "database",
                "source": f"Simulated {WD.ORG} SQLite transducer firmware calibration and hub registry",
                "pull_date": "2026-12-30",
                "license": "Simulated benchmark asset (CC0-1.0 for evaluation)",
            },
            {
                "file": WD.FILES["s1_train_csv"],
                "category": "telemetry_archive",
                "source": f"Simulated {WD.ORG} five-hub shift-interval telemetry and overload score ledger (2024-2026)",
                "pull_date": "2026-12-31",
                "license": "Simulated benchmark asset (CC0-1.0 for evaluation)",
            },
            {
                "file": WD.FILES["s1_target_csv"],
                "category": "deployment_plan",
                "source": f"Simulated {WD.ORG} 2027 Hub-Maasvlakte planned shift telemetry table",
                "pull_date": "2026-12-31",
                "license": "Simulated benchmark asset (CC0-1.0 for evaluation)",
            },
            {
                "file": WD.FILES["s2_train_csv"],
                "category": "dispatch_archive",
                "source": f"Simulated {WD.ORG} historical dispatch telemetry, throttle dial, VFD belt speed, and unit cost log (2024-2026)",
                "pull_date": "2026-12-31",
                "license": "Simulated benchmark asset (CC0-1.0 for evaluation)",
            },
            {
                "file": WD.FILES["s2_target_csv"],
                "category": "deployment_plan",
                "source": f"Simulated {WD.ORG} 2027 Hub-Maasvlakte planned fixed throttle schedule table",
                "pull_date": "2026-12-31",
                "license": "Simulated benchmark asset (CC0-1.0 for evaluation)",
            },
            {
                "file": WD.FILES["s3_train_tsv"],
                "category": "peak_operations_archive",
                "source": f"Simulated {WD.ORG} five-hub peak window telemetry, auxiliary site meters, bypass ratio, and escalation severity log (2024-2026)",
                "pull_date": "2026-12-31",
                "license": "Simulated benchmark asset (CC0-1.0 for evaluation)",
            },
            {
                "file": WD.FILES["s3_target_json"],
                "category": "deployment_plan",
                "source": f"Simulated {WD.ORG} ratified 2027 Hub-Maasvlakte planned peak bypass schedule",
                "pull_date": "2026-12-31",
                "license": "Simulated benchmark asset (CC0-1.0 for evaluation)",
            },
            {
                "file": WD.FILES["grid_xlsx"],
                "category": "auxiliary_commercial",
                "source": "Simulated Dutch APX/EPEX day-ahead wholesale electricity clearing monthly summary (2024-2026)",
                "pull_date": "2026-12-21",
                "license": "Simulated benchmark asset (CC0-1.0 for evaluation)",
            },
            {
                "file": WD.FILES["berth_json"],
                "category": "auxiliary_commercial",
                "source": "Simulated Port of Rotterdam Maasvlakte II quarterly container berth throughput liaison report (2026)",
                "pull_date": "2026-12-22",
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
