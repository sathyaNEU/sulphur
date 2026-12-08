#!/usr/bin/env python3
"""Write ag_task10/metadata.json recording exact provenance, checksums, and neutral file roles."""
import hashlib
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
TARGET_DIR = os.path.join(TASK_DIR, "target")
META_PATH = os.path.join(TASK_DIR, "metadata.json")

DESCS = {
    "MAIR_Reinsurance_Capital_Standard_2027.pdf": (
        "governing_standard",
        "Standard MAIR-RE-2027 defining 2027 underwriting branch scope, additive Gross Program Benefit and Net Program Surplus accounting, the 0.00 EUR M inclusive Switch threshold, and renewal deliverable requirements.",
    ),
    "MAIR_Underwriting_Operations_Charter_2026.pdf": (
        "governing_standard",
        "Operations Charter MAIR-OPS-2026 describing MAIR's seven French commercial-industrial underwriting branches, April 2024 branch code standardization, industrial corridor schedules, corporate holding groups, and IoT endorsement history.",
    ),
    "branch_code_crosswalk.csv": (
        "crosswalk_or_migration_map",
        "Legacy Q1-2024 branch identifier crosswalk mapping MR-B1 through MR-B7 to active underwriting branch codes LYON-CHIM through GREN-ELEC effective 2024-04-01.",
    ),
    "xol_treaty_terms_2027.csv": (
        "reference_register",
        "Proposed 2027 commercial-industrial property catastrophe per-occurrence excess-of-loss layer specification (EUR 3.50M xs EUR 1.20M per 72-hour industrial-corridor occurrence, unlimited free reinstatements).",
    ),
    "insured_site_schedule_2019_2027.csv": (
        "schedule_or_plan",
        "Annual insured industrial site schedules from 2019 through 2027 listing branch, industrial corridor zone cluster ID, site ID, occupancy class, and insured TIV in EUR M.",
    ),
    "site_property_claims_2019_2026.csv": (
        "primary_record",
        "Timestamped settled commercial property claim log from 2019 through 2026 recording claim ID, loss timestamp, branch, industrial corridor zone cluster, site ID, peril group, and gross claim amount in EUR M.",
    ),
    "group_captive_terms_2026.csv": (
        "reference_register",
        "Inuring corporate holding-group aggregate captive stop-loss treaty register for 34 French industrial parent groups recording attachment point, aggregate limit, working claim cap, and pro-rata allocation basis.",
    ),
    "corporate_group_hierarchy_2019_2027.csv": (
        "reference_register",
        "Annual subsidiary-to-parent holding group ownership schedule from 2019 through 2027 recording effective ownership changes, branch membership, and annual subsidiary revenue exposure in EUR M.",
    ),
    "subsidiary_working_losses_2019_2026.csv": (
        "primary_record",
        "Individual settled working-layer general liability and operational claim ledger (capped at 250 kEUR per claim) from 2019 through 2026 across all insured subsidiaries.",
    ),
    "captive_settlement_ledger_2019_2026.csv": (
        "second_grain_source",
        "Historical 2019 through 2026 settled parent holding-group annual aggregate captive stop-loss recovery ledger.",
    ),
    "machinery_plant_register_2026.csv": (
        "frame_or_roster",
        "Insured industrial machinery plant register recording 1,440 covered facilities with branch, inspection district, machinery class, plant age, commissioning year, and machinery sum insured in EUR M.",
    ),
    "pilot_subsidy_waves_2021_2026.csv": (
        "test_or_trial_register",
        "Regional inspection district schedule of the 2021-2024 randomized IoT installation-subsidy voucher pilot and the 2025 high-compliance prerequisite trial.",
    ),
    "machinery_breakdown_pilot_2021_2026.csv": (
        "primary_record",
        "Plant-quarter ceded machinery-breakdown loss and IoT telemetry endorsement log from 2021 through 2026 recording wave code, voucher assignment, sensor installation status, and quarterly ceded loss in EUR M.",
    ),
    "branch_endorsement_rollout_2027.xlsx": (
        "schedule_or_plan",
        "2027 mandatory IoT sensor endorsement rollout schedule specifying branch insured machinery TIV and 2027 mandatory compliance targets effective 2027-01-01.",
    ),
    "reinsurance_program_quotes_2027.xlsx": (
        "quotes_or_costs",
        "2027 reinsurance program net cost quote workbook containing seven binding FIRM_2027 branch quotes alongside three superseded INDICATIVE_2026 autumn indications.",
    ),
    "mair_real_estate_office_leases_2026.csv": (
        "unused_distractor",
        "2026 monthly office rent, utilities, and building charge ledger for MAIR's Lyon headquarters and six regional agency offices.",
    ),
    "lyon_hq_it_helpdesk_tickets_2026.xlsx": (
        "unused_distractor",
        "2026 internal corporate IT helpdesk ticket log across MAIR's Lyon and regional agency offices.",
    ),
    "MAIR_ESG_Commuting_Survey_2026.pdf": (
        "unused_distractor",
        "2026 annual employee commuting and Scope 3 mobility survey prepared by MAIR Workplace Services.",
    ),
}


def write_metadata():
    files = []
    for fn in sorted(DESCS):
        fp = os.path.join(TARGET_DIR, fn)
        raw = open(fp, "rb").read()
        role, desc = DESCS[fn]
        files.append({
            "filename": fn,
            "role": role,
            "size_bytes": len(raw),
            "sha256": hashlib.sha256(raw).hexdigest(),
            "source": "Synthetic deterministic simulation (ag_task10 v3 generator, seed 1097)",
            "pull_date": "2026-12-31",
            "license": "Synthetic benchmark data (CC0-1.0)",
            "description": desc,
        })
    payload = {
        "task": "ag_task10",
        "architecture": "v3",
        "organization": "Mutuelle d'Assurance Industrielle du Rhone",
        "country": "France",
        "currency": "EUR",
        "as_of": "2026-12-31",
        "reporting_cutoff": "2026-12-31",
        "file_count": len(files),
        "usable_file_count": sum(1 for f in files if f["role"] != "unused_distractor"),
        "distractor_count": sum(1 for f in files if f["role"] == "unused_distractor"),
        "files": files,
    }
    with open(META_PATH, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2)
    print(f"Wrote {META_PATH} ({len(files)} files).")


if __name__ == "__main__":
    write_metadata()
