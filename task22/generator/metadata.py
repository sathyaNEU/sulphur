#!/usr/bin/env python3
"""task22/generator/metadata.py (Architecture 7): Emit task22/metadata.json outside target/
with provenance, pull dates, licenses, distractor list, stated_inputs, and field_terms.
Zero graded figures, zero method/stump vocabulary (leak.py sweep 13 clean).
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import world as WD  # noqa: E402

F = WD.FILES


def build_metadata():
    files_meta = {
        F["watch_spells"]: {
            "source": "Red Austral EMS Substation Condition-Watch Extract (simulated operational archive, seed 22701)",
            "pull_date": "2027-01-07",
            "license": "Proprietary simulated dataset (task22)",
            "how_made": "Generated deterministically by task22/generator/pack.py from core.s1_world()",
            "category": "data",
        },
        F["acpu_log"]: {
            "source": "Red Austral Protection Engineering Commissioning Ledger (simulated, seed 22701)",
            "pull_date": "2027-01-06",
            "license": "Proprietary simulated dataset (task22)",
            "how_made": "Generated deterministically by task22/generator/pack.py from core.s1_world()",
            "category": "data",
        },
        F["watch_fleet"]: {
            "source": "Red Austral Active Condition-Watch Fleet Roster as of Dec 2026 (simulated, seed 22701)",
            "pull_date": "2027-01-05",
            "license": "Proprietary simulated dataset (task22)",
            "how_made": "Generated deterministically by task22/generator/pack.py from core.s1_world()",
            "category": "data",
        },
        F["bay_xwalk"]: {
            "source": "Red Austral 2024 EMS Bay Identifier Migration Table (simulated, seed 22701)",
            "pull_date": "2024-07-22",
            "license": "Proprietary simulated dataset (task22)",
            "how_made": "Generated deterministically by task22/generator/pack.py from core.s1_world()",
            "category": "data",
        },
        F["corr_panel"]: {
            "source": "Red Austral HV Corridor Outage Annual Panel (simulated, seed 22701)",
            "pull_date": "2027-01-07",
            "license": "Proprietary simulated dataset (task22)",
            "how_made": "Generated deterministically by task22/generator/pack.py from core.s2_world()",
            "category": "data",
        },
        F["corr_reg"]: {
            "source": "Red Austral HV Corridor Asset Register (simulated, seed 22701)",
            "pull_date": "2026-12-14",
            "license": "Proprietary simulated dataset (task22)",
            "how_made": "Generated deterministically by task22/generator/pack.py from core.s2_world()",
            "category": "data",
        },
        F["bus_flows"]: {
            "source": "Red Austral Quarterly Substation Bus SCADA Telemetry (simulated, seed 22701)",
            "pull_date": "2027-01-08",
            "license": "Proprietary simulated dataset (task22)",
            "how_made": "Generated deterministically by task22/generator/pack.py from core.s2_world()",
            "category": "data",
        },
        F["transfer_plan"]: {
            "source": "Red Austral 2027 Corridor Load-Transfer Schedule (simulated, seed 22701)",
            "pull_date": "2026-12-18",
            "license": "Proprietary simulated dataset (task22)",
            "how_made": "Generated deterministically by task22/generator/pack.py from core.s2_world() and normalized via postprocess.normalize_ooxml",
            "category": "spreadsheet",
        },
        F["ffr_reg"]: {
            "source": "Red Austral Industrial FFR Permanent Enrollment Register (simulated, seed 22701)",
            "pull_date": "2027-01-09",
            "license": "Proprietary simulated dataset (task22)",
            "how_made": "Generated deterministically by task22/generator/pack.py from core.s3_world()",
            "category": "data",
        },
        F["ffr_tel"]: {
            "source": "Red Austral Monthly Active FFR Settlement Telemetry (simulated, seed 22701)",
            "pull_date": "2027-01-09",
            "license": "Proprietary simulated dataset (task22)",
            "how_made": "Generated deterministically by task22/generator/pack.py from core.s3_world()",
            "category": "data",
        },
        F["ffr_roster"]: {
            "source": "Red Austral Active Dec 2026 FFR Roster with 2027 Coverage (simulated, seed 22701)",
            "pull_date": "2027-01-05",
            "license": "Proprietary simulated dataset (task22)",
            "how_made": "Generated deterministically by task22/generator/pack.py from core.s3_world()",
            "category": "data",
        },
        F["peak_hrs"]: {
            "source": "Red Austral 2027 Expected N-1 Contingency Dispatch Schedule (simulated, seed 22701)",
            "pull_date": "2026-11-27",
            "license": "Proprietary simulated dataset (task22)",
            "how_made": "Generated deterministically by task22/generator/pack.py from core.S3_PEAK_HRS_2027",
            "category": "data",
        },
        F["std_pdf"]: {
            "source": "Red Austral Grid Reliability Standard RS-2027 (simulated governing document)",
            "pull_date": "2026-11-24",
            "license": "Proprietary simulated document (task22)",
            "how_made": "Rendered from Word via LibreOffice Writer using officepdf.build",
            "category": "text",
        },
        F["dist_ot"]: {
            "source": "Red Austral 2026 Field Crew Overtime Ledger (simulated operational distractor)",
            "pull_date": "2027-01-08",
            "license": "Proprietary simulated dataset (task22)",
            "how_made": "Generated deterministically by task22/generator/pack.py and normalized via postprocess.normalize_ooxml",
            "category": "spreadsheet",
        },
        F["dist_oil"]: {
            "source": "Red Austral 2026 Insulating Oil Vendor Invoices (simulated operational distractor)",
            "pull_date": "2027-01-06",
            "license": "Proprietary simulated dataset (task22)",
            "how_made": "Generated deterministically by task22/generator/pack.py",
            "category": "data",
        },
        F["dist_comms"]: {
            "source": "Red Austral 2026 SCADA RTU Communications Uptime Log (simulated operational distractor)",
            "pull_date": "2027-01-08",
            "license": "Proprietary simulated dataset (task22)",
            "how_made": "Generated deterministically by task22/generator/pack.py",
            "category": "data",
        },
    }

    return {
        "task": "task22",
        "architecture": 7,
        "organization": WD.ORG,
        "geography": "Chile (six regional HV transmission zones)",
        "as_of": WD.AS_OF,
        "pull_date": "2027-01-09",
        "source": "Simulated operational archives of Red Austral de Transmision S.A. (deterministic seed 22701; no public dataset)",
        "license": "Proprietary simulated dataset (task22)",
        "decision": "Determine mandatory 2027 N-1 standby reserve MWh per transmission zone under RS-2027.",
        "deliverables": list(WD.GOLDEN_FILES),
        "distractor_files": list(WD.DISTRACTOR_FILES),
        "forward_schedule_files": [
            F["transfer_plan"],
            F["peak_hrs"],
            F["ffr_reg"],
            F["ffr_roster"],
        ],
        "stated_inputs": [
            "40", "40.0", "40 ppm",
            "12.5", "36.5", "11.5", "34.5", "14.5", "39.5",
            "500", "1460", "1,460", "460", "1380", "1,380", "580", "1580", "1,580",
            "260", "480", "310", "370", "290", "540",
            "4", "4.00", "0.36", "0.34", "0.26", "0.22", "0.30", "0.48", "0.56",
            "12", "110", "220", "500", "36", "48", "60", "2027",
        ],
        "field_terms": [
            "Atacama", "Biobio", "Coquimbo", "Los Lagos", "Maule", "Valparaiso",
            "Red Austral", "RS-2027", "ACPU", "FFR", "Net EUE", "SCADA", "EMS", "N-1",
            "standby reserve", "condition-watch", "substation", "corridor", "firming",
        ],
        "files": files_meta,
    }


def main():
    meta = build_metadata()
    out_path = os.path.join(TASK_DIR, "metadata.json")
    with open(out_path, "w", encoding="utf-8") as fh:
        json.dump(meta, fh, indent=2)
        fh.write("\n")
    print(f"Wrote {out_path} ({len(meta['files'])} files documented)")


if __name__ == "__main__":
    main()
