#!/usr/bin/env python3
"""Write ag_task2/metadata.json documenting provenance, pull date, license, and SHA256 for every shipped file."""
import hashlib
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)

FILE_INFO = {
    "Official_Labour_Register_Methodology.pdf": ("pdf", "governing_standard", "JILRO CY 2026 official active resident employment scope, additive reconciliation identity, 5% tolerance rule, bridge ranking rule, and deliverable specifications"),
    "Provincial_Field_Operations_Manual.pdf": ("pdf", "governing_standard", "JILRO 2026 operational feed notes covering record keys, mixed date formats, three agency screening feeds, household diary outreach protocols, and non-payroll register frames"),
    "Aarhus_Office_Lease_Summary.pdf": ("pdf", "unused_distractor", "2026 Aarhus headquarters commercial lease renewal, satellite office occupancy, parking, and facilities lighting summary"),
    "provincial_payroll_summary_2026.xlsx": ("xlsx", "frame_or_roster", "Active 2026 deduplicated raw provincial payroll job totals and Small/Medium/Large employer tier shares alongside a superseded 2025 preliminary pilot sheet"),
    "provincial_household_frame_2026.xlsx": ("xlsx", "frame_or_roster", "2026 provincial working-age resident household frames in thousands and exact units"),
    "municipal_district_heating_tariff_2026.xlsx": ("xlsx", "unused_distractor", "2026 Danish municipal district heating variable MWh tariffs, fixed capacity charges, and renewable fuel shares"),
    "agency_validation_screens_2026.csv": ("csv", "primary_record", "2026 sampled payroll spells across eight provinces and three employer tiers screened independently by Tax, Social Insurance, and Municipal Residency agencies"),
    "household_informal_diary_2025_2026.csv": ("csv", "panel_or_survey_sample", "2025-2026 provincial household informal-work interviews with randomized anonymity-letter and independent-enumerator outreach assignments, diary completion status, and weekly informal hours"),
    "census_2021_nonpayroll_joint.csv": ("csv", "second_grain_source", "2021 decennial register baseline cross-tabulating non-payroll headcounts by province, economic group, and age band"),
    "tax_nonpayroll_sector_marginals_2025_2026.csv": ("csv", "frame_or_roster", "Complete 2025 and 2026 Tax Authority one-way non-payroll worker totals by province and economic sector"),
    "social_nonpayroll_age_marginals_2025_2026.csv": ("csv", "frame_or_roster", "Complete 2025 and 2026 Social Security Directorate one-way non-payroll worker totals by province and age band"),
    "voluntary_nonpayroll_subregister_2026.csv": ("csv", "primary_record", "2026 voluntary digital non-payroll establishment filings reporting total workers and primary-job core workers by province, sector, and age band"),
    "voluntary_nonpayroll_subregister_2025.csv": ("csv", "primary_record", "2025 voluntary digital non-payroll establishment filings reporting total workers and primary-job core workers by province, sector, and age band"),
    "danish_province_reference_2026.csv": ("csv", "frame_or_roster", "Descriptive geographic and regional office metadata for Denmark's eight statistical provinces"),
    "danish_coastal_ferry_traffic_2026.csv": ("csv", "unused_distractor", "2026 monthly sailings, passenger counts, and vehicle volumes across eight Danish domestic coastal ferry routes"),
}


def _sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for ch in iter(lambda: f.read(65536), b""):
            h.update(ch)
    return h.hexdigest()


def write_metadata():
    tdir = os.path.join(TASK_DIR, "target")
    files_meta = []
    for fn in sorted(os.listdir(tdir)):
        fpath = os.path.join(tdir, fn)
        cat, role, desc = FILE_INFO[fn]
        files_meta.append({
            "filename": fn,
            "category": cat,
            "role": role,
            "bytes": os.path.getsize(fpath),
            "sha256": _sha256(fpath),
            "source": "Synthetic deterministic simulation (ag_task2/generator/core.py SEED=6209 + pack.py)",
            "pull_date": "2026-12-31",
            "license": "CC0-1.0 (synthetic benchmark data)",
            "description": desc,
        })
    meta = {
        "task": "ag_task2",
        "architecture": "v3",
        "organization": "Jutland and Islands Labour Register Office (Aarhus, Denmark)",
        "currency": "DKK",
        "as_of_date": "2026-12-31",
        "pull_date": "2026-12-31",
        "source": "Synthetic deterministic simulation (ag_task2/generator/core.py SEED=6209)",
        "license": "CC0-1.0 (synthetic benchmark data)",
        "file_count": len(files_meta),
        "categories": sorted({f["category"] for f in files_meta}),
        "files": files_meta,
    }
    out = os.path.join(TASK_DIR, "metadata.json")
    with open(out, "w", encoding="utf-8") as f:
        json.dump(meta, f, indent=2)
        f.write("\n")
    print(f"Wrote metadata.json ({len(files_meta)} files).")


if __name__ == "__main__":
    write_metadata()
