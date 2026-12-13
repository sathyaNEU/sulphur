#!/usr/bin/env python3
"""task6/generator/metadata.py (Architecture 17): Emit task6/metadata.json outside target/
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
        "architecture": 17,
        "organization": WD.ORG,
        "geography": "Poland",
        "currency": "PLN",
        "plan_year": WD.PLAN_YEAR,
        "as_of": WD.AS_OF,
        "archive_window": f"{WD.ARCHIVE_START} to {WD.ARCHIVE_END}",
        "decision_summary": (
            "Select the single precision optical-glass production line at Krakowskie Zaklady "
            "Optyki Precyzyjnej S.A. carrying the highest projected 2026 non-conformance burden "
            "per 1,000 finished blanks for the company's sole 2026 metrology overhaul slot."
        ),
        "deliverables": list(WD.GOLDEN_FILES.values()),
        "distractor_files": list(WD.DISTRACTOR_FILES),
        "stated_inputs": [
            "0.48", "0.50", "0.55",
            "2.4", "2.40", "2.45", "2.6", "2.60", "3.2", "3.20", "4.2", "4.20",
            "3", "12.0", "18.0", "43.0", "52", "1000", "1,000", "1096", "1,096",
            "2023", "2024", "2025", "2026",
        ],
        "field_terms": [
            "optical-glass production line",
            "annealing birefringence",
            "grinding sub-surface crack",
            "laser wavefront-RMS",
            "slurry-contamination scratch",
            "metrology overhaul",
            "non-conformance burden",
        ],
        "sources": [
            {
                "file": WD.FILES["notice_pdf"],
                "category": "governing_document",
                "source": f"Simulated {WD.ORG} internal quality notice (KZOP/QM/2025-12)",
                "pull_date": "2025-12-15",
                "license": "Synthetic proprietary benchmark asset (CC0-1.0 for benchmark evaluation)",
            },
            {
                "file": WD.FILES["memo_docx"],
                "category": "narrative_memo",
                "source": f"Simulated {WD.ORG} Krakow metrology review minutes",
                "pull_date": "2025-12-18",
                "license": "Synthetic proprietary benchmark asset (CC0-1.0 for benchmark evaluation)",
            },
            {
                "file": WD.FILES["biref_csv"],
                "category": "metrology_log",
                "source": f"Simulated {WD.ORG} annealing polariscope inspection archive (2023-2025)",
                "pull_date": "2025-12-31",
                "license": "Synthetic proprietary benchmark asset (CC0-1.0 for benchmark evaluation)",
            },
            {
                "file": WD.FILES["kiln_seq_csv"],
                "category": "process_sequence",
                "source": f"Simulated {WD.ORG} annealing kiln chamber controller sequence log (2023-2025)",
                "pull_date": "2025-12-30",
                "license": "Synthetic proprietary benchmark asset (CC0-1.0 for benchmark evaluation)",
            },
            {
                "file": WD.FILES["kiln_sched_csv"],
                "category": "operating_schedule",
                "source": f"Simulated {WD.ORG} 2026 kiln campaign schedule export",
                "pull_date": "2025-12-12",
                "license": "Synthetic proprietary benchmark asset (CC0-1.0 for benchmark evaluation)",
            },
            {
                "file": WD.FILES["crack_csv"],
                "category": "metrology_log",
                "source": f"Simulated {WD.ORG} optical grinding sub-surface crack metrology log (2023-2025)",
                "pull_date": "2025-12-31",
                "license": "Synthetic proprietary benchmark asset (CC0-1.0 for benchmark evaluation)",
            },
            {
                "file": WD.FILES["slurry_cert_csv"],
                "category": "supplier_register",
                "source": f"Simulated {WD.ORG} incoming abrasive slurry batch certificates (2023-2025)",
                "pull_date": "2025-12-29",
                "license": "Synthetic proprietary benchmark asset (CC0-1.0 for benchmark evaluation)",
            },
            {
                "file": WD.FILES["grind_sched_csv"],
                "category": "operating_schedule",
                "source": f"Simulated {WD.ORG} 2026 quarterly grinding and slurry allocation schedule",
                "pull_date": "2025-12-12",
                "license": "Synthetic proprietary benchmark asset (CC0-1.0 for benchmark evaluation)",
            },
            {
                "file": WD.FILES["wavefront_csv"],
                "category": "historian_telemetry",
                "source": f"Simulated {WD.ORG} cleanroom laser interferometer historian export (2023-2025)",
                "pull_date": "2025-12-31",
                "license": "Synthetic proprietary benchmark asset (CC0-1.0 for benchmark evaluation)",
            },
            {
                "file": WD.FILES["scratch_ep_csv"],
                "category": "quality_events",
                "source": f"Simulated {WD.ORG} polishing scratch quality-hold episode ledger (2023-2025)",
                "pull_date": "2025-12-31",
                "license": "Synthetic proprietary benchmark asset (CC0-1.0 for benchmark evaluation)",
            },
            {
                "file": WD.FILES["particle_csv"],
                "category": "historian_telemetry",
                "source": f"Simulated {WD.ORG} shared polishing-slurry loop particle counter archive (2023-2025)",
                "pull_date": "2025-12-31",
                "license": "Synthetic proprietary benchmark asset (CC0-1.0 for benchmark evaluation)",
            },
            {
                "file": WD.FILES["maint_csv"],
                "category": "maintenance_log",
                "source": f"Simulated {WD.ORG} polishing line scheduled maintenance outage register (2023-2025)",
                "pull_date": "2025-12-31",
                "license": "Synthetic proprietary benchmark asset (CC0-1.0 for benchmark evaluation)",
            },
            {
                "file": WD.FILES["power_csv"],
                "category": "auxiliary_commercial",
                "source": "Simulated Polish regional industrial electricity tariff schedule (2023-2025)",
                "pull_date": "2025-12-22",
                "license": "Synthetic proprietary benchmark asset (CC0-1.0 for benchmark evaluation)",
            },
            {
                "file": WD.FILES["cullet_xlsx"],
                "category": "auxiliary_commercial",
                "source": f"Simulated {WD.ORG} cullet recycling and polishing pad stockroom workbook (2023-2025)",
                "pull_date": "2025-12-23",
                "license": "Synthetic proprietary benchmark asset (CC0-1.0 for benchmark evaluation)",
            },
        ],
    }
    out_path = os.path.join(TASK_DIR, "metadata.json")
    with open(out_path, "w", encoding="utf-8") as fh:
        json.dump(meta, fh, indent=2)
    print(f"Wrote {out_path} ({len(meta['sources'])} sources)")


if __name__ == "__main__":
    write_metadata()
