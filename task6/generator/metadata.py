#!/usr/bin/env python3
"""task6/generator/metadata.py (Architecture 18): Emit task6/metadata.json outside target/
with source, pull date, license, distractor_files, as_of, stated_inputs, and field_terms
(never naming any statistical method, generator seed, or graded figure).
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
        "architecture": 18,
        "organization": WD.ORG,
        "geography": WD.GEOGRAPHY,
        "currency": WD.CURRENCY,
        "plan_year": WD.PLAN_YEAR,
        "as_of": WD.AS_OF,
        "archive_window": f"{WD.ARCHIVE_START} to {WD.ARCHIVE_END}",
        "decision_summary": (
            "Determine when in 2027 projected annualized severe-breach exposure at Schelde "
            "Procesinstallaties NV first crosses the EUR 2.40 million covenant ceiling and "
            "which 2027 quarters require external standby cover."
        ),
        "deliverables": list(WD.GOLDEN_FILES.values()),
        "distractor_files": list(WD.DISTRACTOR_FILES),
        "stated_inputs": [
            "2.4", "2.40", "27.0", "68.0", "110", "165", "273.15", "280.0",
            "365", "480", "720", "112,000", "112000", "0.112", "2,500", "2500",
            "2022", "2023", "2024", "2025", "2026", "2027",
        ],
        "field_terms": [
            "core embrittlement",
            "mechanical seal",
            "preventive replacement",
            "thermal rise",
            "ambient circulation",
            "covenant ceiling",
            "standby cover",
            "eddy-current",
            "ultrasonic attenuation",
        ],
        "sources": [
            {
                "file": WD.FILES["spec_pdf"],
                "category": "governing_document",
                "source": f"Simulated {WD.ORG} technical covenant specification (SP-COV-2027)",
                "pull_date": "2026-12-14",
                "license": "Simulated benchmark asset (CC0-1.0 for evaluation)",
            },
            {
                "file": WD.FILES["circular_docx"],
                "category": "narrative_memo",
                "source": f"Simulated {WD.ORG} Antwerp engineering operations circular (SP-OPS-2026-12)",
                "pull_date": "2026-12-17",
                "license": "Simulated benchmark asset (CC0-1.0 for evaluation)",
            },
            {
                "file": WD.FILES["sqlite_db"],
                "category": "database",
                "source": f"Simulated {WD.ORG} laboratory metrology bench, skid asset register, and firmware revision database (2022-2026)",
                "pull_date": "2026-12-31",
                "license": "Simulated benchmark asset (CC0-1.0 for evaluation)",
            },
            {
                "file": WD.FILES["field_csv"],
                "category": "inspection_log",
                "source": f"Simulated {WD.ORG} pre-campaign dual-probe inline inspection export (2026)",
                "pull_date": "2026-12-31",
                "license": "Simulated benchmark asset (CC0-1.0 for evaluation)",
            },
            {
                "file": WD.FILES["seals_csv"],
                "category": "maintenance_log",
                "source": f"Simulated {WD.ORG} mechanical seal replacement lifecycle archive (2022-2026)",
                "pull_date": "2026-12-31",
                "license": "Simulated benchmark asset (CC0-1.0 for evaluation)",
            },
            {
                "file": WD.FILES["idle_tsv"],
                "category": "historian_telemetry",
                "source": f"Simulated {WD.ORG} idle zero-load ambient circulation thermal baseline extract (2023-2026)",
                "pull_date": "2026-12-31",
                "license": "Simulated benchmark asset (CC0-1.0 for evaluation)",
            },
            {
                "file": WD.FILES["active_csv"],
                "category": "historian_telemetry",
                "source": f"Simulated {WD.ORG} active production outlet thermal telemetry extract (2023-2026)",
                "pull_date": "2026-12-31",
                "license": "Simulated benchmark asset (CC0-1.0 for evaluation)",
            },
            {
                "file": WD.FILES["schedule_json"],
                "category": "operating_schedule",
                "source": f"Simulated {WD.ORG} ratified 2027 quarterly preventive replacement and campaign schedule",
                "pull_date": "2026-12-15",
                "license": "Simulated benchmark asset (CC0-1.0 for evaluation)",
            },
            {
                "file": WD.FILES["alloy_json"],
                "category": "auxiliary_commercial",
                "source": "Simulated European alloy mill EN 10204 Type 3.1 chemical batch certificates (2024-2026)",
                "pull_date": "2026-12-21",
                "license": "Simulated benchmark asset (CC0-1.0 for evaluation)",
            },
            {
                "file": WD.FILES["operator_xlsx"],
                "category": "auxiliary_regulatory",
                "source": f"Simulated {WD.ORG} Belgian statutory pressure-vessel technician licensing roster (2026)",
                "pull_date": "2026-12-18",
                "license": "Simulated benchmark asset (CC0-1.0 for evaluation)",
            },
            {
                "file": WD.FILES["tariff_txt"],
                "category": "auxiliary_commercial",
                "source": "Simulated Antwerp chemical cluster industrial cryogenic nitrogen tariff bulletin (2026)",
                "pull_date": "2026-12-22",
                "license": "Simulated benchmark asset (CC0-1.0 for evaluation)",
            },
        ],
    }
    out_path = os.path.join(TASK_DIR, "metadata.json")
    with open(out_path, "w", encoding="utf-8") as fh:
        json.dump(meta, fh, indent=2)
    print(f"Wrote {out_path} ({len(meta['sources'])} sources)")


if __name__ == "__main__":
    write_metadata()
