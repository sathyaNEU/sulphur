#!/usr/bin/env python3
"""task6/generator/metadata.py (Architecture 15): Emit task6/metadata.json outside target/
with source, pull date, license, distractor_files, as_of, stated_inputs, and field_terms
(never naming any statistical method or graded figure).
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
        "architecture": 15,
        "organization": WD.ORG,
        "geography": "Austria",
        "currency": "EUR",
        "treaty_period": WD.TREATY_PERIOD,
        "as_of": WD.AS_OF,
        "archive_window": f"{WD.ARCHIVE_START} to {WD.ARCHIVE_END}",
        "decision_summary": (
            "Determine the FY2028 treaty placement tier for each of Danube Industrial Systems Mutual "
            "GmbH's seven Austrian industrial equipment lines on closed 2024 to 2026 operating archives."
        ),
        "deliverables": list(WD.GOLDEN_FILES.values()),
        "distractor_files": list(WD.DISTRACTOR_FILES),
        "stated_inputs": [
            "0.55", "1.05", "0.60", "2.0", "15", "16", "16.0", "22", "42", "42.0", "45",
            "50", "70", "70.0", "85", "85.0", "85,000", "126", "126.0", "135", "200",
            "265", "265.0", "365", "365.0", "600", "1000", "1,000", "1096", "1,096",
            "2024", "2025", "2026", "2027", "2028",
        ],
        "field_terms": [
            "degraded occupancy",
            "severe claim exceedance",
            "SLA-excess disruption",
            "clearance_ratio",
            "worksheet edition",
            "quota share",
            "reinsurance cession",
            "retention boundary",
            "fleet-block",
        ],
        "files": [
            {
                "filename": WD.FILES["basis_pdf"],
                "category": "document",
                "format": "pdf",
                "source": "Simulated internal underwriting standard authored for Danube Industrial Systems Mutual GmbH",
                "pull_date": "2026-12-16",
                "license": "CC-BY-4.0 (original authored benchmark asset)",
                "role": "Governing FY2028 treaty retention basis, exposure weights, operational definitions, and deliverable scope.",
            },
            {
                "filename": WD.FILES["briefing_docx"],
                "category": "document",
                "format": "docx",
                "source": "Simulated Mutual Trustees treaty committee briefing note",
                "pull_date": "2026-12-15",
                "license": "CC-BY-4.0 (original authored benchmark asset)",
                "role": "Committee record confirming FY2028 timetable ratification date, archive freeze, and operational administration.",
            },
            {
                "filename": WD.FILES["unit_reg"],
                "category": "tabular",
                "format": "csv",
                "source": "Simulated insured Austrian industrial equipment unit registry (SEED 61501)",
                "pull_date": "2027-01-07",
                "license": "CC-BY-4.0 (original authored benchmark asset)",
                "role": "Active insured unit register covering all seven equipment classes across 2024 to 2026.",
            },
            {
                "filename": WD.FILES["inspections"],
                "category": "tabular",
                "format": "csv",
                "source": "Simulated irregular field diagnostic inspection log (SEED 61501)",
                "pull_date": "2027-01-13",
                "license": "CC-BY-4.0 (original authored benchmark asset)",
                "role": "Primary timestamped field diagnostic visit log recording instantaneous NORMAL or DEGRADED status.",
            },
            {
                "filename": WD.FILES["appraisals"],
                "category": "tabular",
                "format": "csv",
                "source": "Simulated preliminary bracketed field repair appraisal log (SEED 61501)",
                "pull_date": "2027-01-08",
                "license": "CC-BY-4.0 (original authored benchmark asset)",
                "role": "Preliminary bracketed field adjuster claim appraisals across six fixed EUR severity brackets.",
            },
            {
                "filename": WD.FILES["ws_assign"],
                "category": "tabular",
                "format": "csv",
                "source": "Simulated central claims intake worksheet rotation log (SEED 61501)",
                "pull_date": "2027-01-07",
                "license": "CC-BY-4.0 (original authored benchmark asset)",
                "role": "Claim-level intake assignment linking each claim_id to printed worksheet edition WS_1, WS_2, or WS_3.",
            },
            {
                "filename": WD.FILES["ws_sched"],
                "category": "tabular",
                "format": "csv",
                "source": "Simulated stationery reference schedule (SEED 61501)",
                "pull_date": "2024-01-03",
                "license": "CC-BY-4.0 (original authored benchmark asset)",
                "role": "Lookup schedule listing opening printed reference amounts for worksheet editions WS_1, WS_2, and WS_3.",
            },
            {
                "filename": WD.FILES["daily_load"],
                "category": "tabular",
                "format": "csv",
                "source": "Simulated daily equipment-class load and disruption log (SEED 61501)",
                "pull_date": "2027-01-11",
                "license": "CC-BY-4.0 (original authored benchmark asset)",
                "role": "Daily operating load index, scheduled servicing flag, and fleet-block disruption hours across 2024 to 2026.",
            },
            {
                "filename": WD.FILES["unit_events"],
                "category": "tabular",
                "format": "csv",
                "source": "Simulated sub-daily operational disruption event spine (SEED 61501)",
                "pull_date": "2027-01-12",
                "license": "CC-BY-4.0 (original authored benchmark asset)",
                "role": "Large secondary operational ticket log reconciling daily disruption hours once VOID_DUP rows are excluded.",
            },
            {
                "filename": WD.FILES["service_log"],
                "category": "tabular",
                "format": "csv",
                "source": "Simulated scheduled servicing batch log (SEED 61501)",
                "pull_date": "2027-01-11",
                "license": "CC-BY-4.0 (original authored benchmark asset)",
                "role": "Historical scheduled plant servicing runs logging nominal and actual window hours and clearance_ratio.",
            },
            {
                "filename": WD.FILES["timetable"],
                "category": "tabular",
                "format": "csv",
                "source": "Simulated FY2028 plant servicing timetable export (SEED 61501)",
                "pull_date": "2026-12-17",
                "license": "CC-BY-4.0 (original authored benchmark asset)",
                "role": "Ratified 2026-12-10 FY2028 servicing timetable and superseded 2026-09-18 preliminary revision.",
            },
            {
                "filename": WD.FILES["dist_wages"],
                "category": "tabular",
                "format": "csv",
                "source": "Simulated Austrian regional industrial wage index (SEED 61501)",
                "pull_date": "2027-01-05",
                "license": "CC-BY-4.0 (original authored benchmark asset)",
                "role": "Unlabelled distractor: quarterly Austrian industrial maintenance wage series unused in treaty loss burden.",
            },
            {
                "filename": WD.FILES["dist_office"],
                "category": "spreadsheet",
                "format": "xlsx",
                "source": "Simulated Vienna and Linz administrative branch lease and power ledger (SEED 61501)",
                "pull_date": "2027-01-04",
                "license": "CC-BY-4.0 (original authored benchmark asset)",
                "role": "Unlabelled distractor: office administration expense workbook unused in treaty loss burden.",
            },
            {
                "filename": WD.FILES["dist_customs"],
                "category": "tabular",
                "format": "csv",
                "source": "Simulated EU CN-8 industrial spare-parts customs duty schedule (SEED 61501)",
                "pull_date": "2027-01-04",
                "license": "CC-BY-4.0 (original authored benchmark asset)",
                "role": "Unlabelled distractor: spare-parts customs tariff schedule unused in treaty loss burden.",
            },
        ],
    }
    out_path = os.path.join(TASK_DIR, "metadata.json")
    txt = json.dumps(meta, indent=2) + "\n"
    assert "\u2014" not in txt and "\u2013" not in txt
    with open(out_path, "w", encoding="utf-8") as fh:
        fh.write(txt)
    print(f"Wrote {out_path} ({len(txt):,} bytes)")
    return out_path


if __name__ == "__main__":
    write_metadata()
