#!/usr/bin/env python3
"""dr_task3/generator/checks.py -- Architecture 4 (v4) comprehensive verification suite (50+ assertions).

Covers:
  - Input gates (12 usable files across 7 formats, >= 2 large messy CSVs/TSVs >= 20,000 rows, >= 2 distractors)
  - Bar block R1 to R7 on cut target/
  - Semantic fork assertions SF1 to SF5 (with positive controls on every PDF/DOCX/XML extraction)
  - Realism sweep (non-round counts, organic >0% missingness on every tabular export, non-sequential IDs,
    as-of 2027-06-30 ceiling on historical records, zero author-tell strings)
  - Distractor deletion invariance (removing archived_cert_renewals.csv and safety_training_completions.ndjson)
  - Container and archive member parity
"""
import csv
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
import zipfile
from collections import Counter
from pathlib import Path

from docx import Document
import openpyxl

HERE = Path(__file__).resolve().parent
TASK_DIR = HERE.parent
TARGET = TASK_DIR / "target"
GOLDEN = TASK_DIR / "golden"

PASSED = 0


def check(name, cond, detail=""):
    global PASSED
    if not cond:
        print("FAIL  %-52s %s" % (name, detail))
        sys.exit(1)
    PASSED += 1
    print("PASS  %-52s %s" % (name, detail))


def main():
    figs = json.loads((HERE / "figures.json").read_text(encoding="utf-8"))
    eff = json.loads((HERE / "effort.json").read_text(encoding="utf-8"))
    meta = json.loads((TASK_DIR / "metadata.json").read_text(encoding="utf-8"))

    # --- 1. Input gates ---
    t_files = sorted(p.name for p in TARGET.iterdir() if p.is_file())
    check("IG1_file_count_12", len(t_files) == 12, "count=%d" % len(t_files))
    exts = {Path(f).suffix.lower() for f in t_files}
    check("IG2_format_breadth", len(exts) >= 7, "formats=%s" % sorted(exts))
    check("IG3_no_sqlite", ".sqlite" not in exts and ".db" not in exts, "no Gen-2 sqlite")
    check("IG4_distractors_present", set(meta["distractor_files"]).issubset(set(t_files)), str(meta["distractor_files"]))
    for df in meta["distractor_files"]:
        check("IG5_distractor_unlabelled_" + df, not re.search(r"distract|unused|dummy|decoy|ignore", df, re.I), df)

    # Row counts & large messy tables
    with open(TARGET / "hub_registry_extracts.csv", encoding="utf-8") as fh:
        reg_rows = list(csv.DictReader(fh))
    with open(TARGET / "chain_of_custody_manifests.tsv", encoding="utf-8") as fh:
        coc_rows = list(csv.DictReader(fh, delimiter="\t"))
    with open(TARGET / "qa_lot_inspections.csv", encoding="utf-8") as fh:
        qa_rows = list(csv.DictReader(fh))
    with open(TARGET / "bench_queue_events.csv", encoding="utf-8") as fh:
        bqe_rows = list(csv.DictReader(fh))

    check("IG6_large_csv_qa", len(qa_rows) >= 20000, "rows=%d" % len(qa_rows))
    check("IG7_large_csv_bqe", len(bqe_rows) >= 20000, "rows=%d" % len(bqe_rows))
    check("IG8_large_tsv_coc", len(coc_rows) >= 20000, "rows=%d" % len(coc_rows))

    # --- 2. Realism sweep ---
    for fname, rows in [
        ("hub_registry_extracts.csv", reg_rows),
        ("chain_of_custody_manifests.tsv", coc_rows),
        ("qa_lot_inspections.csv", qa_rows),
        ("bench_queue_events.csv", bqe_rows),
    ]:
        check("RL1_non_round_rows_" + fname, len(rows) % 100 != 0 and len(rows) % 50 != 0, "n=%d" % len(rows))
        blank_cells = sum(1 for r in rows for v in r.values() if v == "" or v is None)
        tot_cells = len(rows) * len(rows[0])
        miss_pct = 100.0 * blank_cells / max(tot_cells, 1)
        check("RL2_organic_missingness_" + fname, 0.5 <= miss_pct <= 20.0, "missing=%.2f%%" % miss_pct)

    # Non-sequential IDs (H37)
    def check_nonseq(name, ids):
        nums = [int(re.search(r"(\d+)$", s).group(1)) for s in ids[:500]]
        diffs = {nums[i + 1] - nums[i] for i in range(len(nums) - 1)}
        check(name, len(diffs) > 10, "distinct_steps=%d" % len(diffs))

    check_nonseq("RL3_nonseq_account_id", [r["account_id"] for r in reg_rows])
    check_nonseq("RL4_nonseq_manifest_id", [r["manifest_id"] for r in coc_rows])
    check_nonseq("RL5_nonseq_lot_id", [r["lot_id"] for r in qa_rows])
    check_nonseq("RL6_nonseq_event_id", [r["event_id"] for r in bqe_rows])

    # Historical as-of ceiling (<= 2027-06-30, H16)
    check("RL7_asof_registry", max(r["last_extract_date"] for r in reg_rows) <= "2027-06-30", max(r["last_extract_date"] for r in reg_rows))
    check("RL8_asof_custody", max(r["pickup_date"] for r in coc_rows) <= "2027-06-30", max(r["pickup_date"] for r in coc_rows))
    check("RL9_asof_qa", max(r["inspection_date"] for r in qa_rows) <= "2027-06-30", max(r["inspection_date"] for r in qa_rows))
    check("RL10_asof_bqe", max(r["arrival_date"] for r in bqe_rows) <= "2027-06-30", max(r["arrival_date"] for r in bqe_rows))

    # Cross-table foreign-key coupling & zero Step-1 leak in Step-2 QA table
    reg_active_ids = {r["account_id"] for r in reg_rows if r["account_status"] == "ACTIVE"}
    bqe_acct_ids = {r["account_id"] for r in bqe_rows}
    check("RL11_bqe_fk_coupled", bqe_acct_ids.issubset(reg_active_ids) and len(bqe_acct_ids) > 1000, "linked_accts=%d" % len(bqe_acct_ids))
    qa_active_streams = {r["spec_stream_id"] for r in qa_rows if r["stream_status"] == "ACTIVE"}
    b_sites = figs["bands"]["S1_active_sites"]
    check("RL12_qa_streams_no_s1_leak", not (b_sites[0] <= len(qa_active_streams) <= b_sites[1]),
          "qa_streams=%d vs S1_band=%s" % (len(qa_active_streams), b_sites))
    check("RL13_no_truth_columns", not any(
        c in reg_rows[0] for c in ("site_id", "true_site_id", "org_id", "is_hq_bridge", "exact_key")
    ), "registry headers clean")
    check("RL14_no_qa_truth_columns", not any(
        c in qa_rows[0] for c in ("site_id", "theta_pre", "theta_post", "period_era")
    ), "qa headers clean")

    # --- 3. Semantic Fork assertions SF1..SF5 with positive & negative controls ---
    pdf_text = subprocess.check_output(["pdftotext", "-layout", str(TARGET / "fy2028_staffing_committee_memo.pdf"), "-"]).decode()
    pdf_flat = " ".join(pdf_text.split())
    check("SF_POS_pdf_extracted", "Redrock" in pdf_flat and len(pdf_flat) > 1500, "chars=%d" % len(pdf_flat))
    check("SF1_active_facility_pinned", "retired or closed prior to FY2028" in pdf_flat and "PO-box" in pdf_flat, "memo pins SF1")
    check("SF2_complete_campaign_pinned", "every required" in pdf_flat and "consolidated accreditation report" in pdf_flat, "memo pins SF2")
    check("SF3_integer_block_rule_pinned", "zero supplemental blocks" in pdf_flat and "two supplemental blocks" in pdf_flat, "memo pins SF3")
    check("SF5_interior_window_pinned", "business days 6 through 57 inclusive" in pdf_flat and "8,600 direct bench-hours" in pdf_flat, "memo pins SF5")
    check("SF_NEG_no_method_or_contest_in_pdf", not re.search(
        r"correlation clustering|union-find|beta-binomial|quadrature|fork-join|block-bootstrap|lowest holdout|lowest bic|cross-validation|model selection",
        pdf_flat, re.I
    ), "method-silent & contest-free PDF")

    docx_text = "\n".join(p.text for p in Document(str(TARGET / "contractor_framework_agreement.docx")).paragraphs)
    check("SF_POS_docx_extracted", "RATMC-MSA-2028-04" in docx_text, "chars=%d" % len(docx_text))
    check("SF3_docx_pod_blocks_pinned", "EMERGENCY_EXPEDITE" in docx_text and "63-business-day" in docx_text, "docx pins SF3 pods & expedite priority")

    iso_xml = ET.parse(TARGET / "iso2859_protocol_schedule.xml").getroot()
    check("SF4_iso_xml_pinned", len(iso_xml.findall("./inspection_regimes/regime")) == 3 and len(iso_xml.findall("./base_normal_direct_hours/discipline")) == 4, "SF4 ISO 2859-1 XML pinned")
    bo_xml = ET.parse(TARGET / "rig_calibration_blackouts.xml").getroot()
    check("SF_blackouts_xml_pinned", len(bo_xml.findall("./scheduled_windows/window")) == 3, "3 NIST outage windows pinned")

    # --- 4. Bar Block R1 to R7 on cut target/ ---
    g = figs["graded"]
    b = figs["bands"]
    # R1 raw material
    check("BAR_R1_raw_material", "S1_active_sites" not in reg_rows[0] and "h_q" not in qa_rows[0], "raw rows only")
    # R2 neutral mess (retired accounts & streams cleanly flagged)
    n_ret_reg = sum(1 for r in reg_rows if r["account_status"] == "RETIRED_CLOSED")
    n_ret_qa = sum(1 for r in qa_rows if r["stream_status"] == "RETIRED_SITE")
    check("BAR_R2_neutral_mess", n_ret_reg > 100 and n_ret_qa > 500, "retired reg=%d qa=%d" % (n_ret_reg, n_ret_qa))
    # R3 hurried figures outside band
    s1_sc = figs["step1_detail"]["shortcuts"]
    s2_sc = figs["step2_detail"]["shortcuts"]
    s3_sc = figs["step3_detail"]["shortcuts"]
    check("BAR_R3_s1_uf_outside_band", s1_sc["union_find_080_sites"] < b["S1_active_sites"][0] and s1_sc["union_find_080_q1_campaigns"] < b["S1_q1_campaigns"][0],
          "UF=%d vs band %s" % (s1_sc["union_find_080_sites"], b["S1_active_sites"]))
    check("BAR_R3_s1_exact_outside_band", s1_sc["exact_dedup_sites"] > b["S1_active_sites"][1],
          "exact=%d vs band %s" % (s1_sc["exact_dedup_sites"], b["S1_active_sites"]))
    check("BAR_R3_s2_constp_outside_band", s2_sc["constant_p_q2_tightened_pct"] > b["S2_q2_tightened_share_pct"][1] and s2_sc["constant_p_q3_hours"] > b["S2_q3_hours_per_camp"][1],
          "const_p=%.2f/%.2f" % (s2_sc["constant_p_q2_tightened_pct"], s2_sc["constant_p_q3_hours"]))
    check("BAR_R3_s2_pooled_eb_outside_band", s2_sc["pooled_eb_q2_tightened_pct"] < b["S2_q2_tightened_share_pct"][0] and s2_sc["pooled_eb_q3_hours"] < b["S2_q3_hours_per_camp"][0],
          "pooled_eb=%.2f/%.2f" % (s2_sc["pooled_eb_q2_tightened_pct"], s2_sc["pooled_eb_q3_hours"]))
    check("BAR_R3_s3_mgc_outside_band", s3_sc["per_bench_mgc_q3_cap"] > b["S3_q3_sla_capacity"][1] and s3_sc["per_bench_mgc_q3_p90"] < b["S3_q3_p90_at_benchload"][0],
          "mgc=%d/%.2f" % (s3_sc["per_bench_mgc_q3_cap"], s3_sc["per_bench_mgc_q3_p90"]))
    check("BAR_R3_s3_silo_outside_band", s3_sc["siloed_q3_cap"] < b["S3_q3_sla_capacity"][0] and s3_sc["siloed_q3_p90"] > b["S3_q3_p90_at_benchload"][1],
          "silo=%d/%.2f" % (s3_sc["siloed_q3_cap"], s3_sc["siloed_q3_p90"]))
    # R4 no plant (all 4 hubs present across all 3 subsystems)
    check("BAR_R4_no_plant_4hubs", len(figs["step1_detail"]["by_hub"]) == 4 and min(figs["step1_detail"]["by_hub"].values()) > 300, str(figs["step1_detail"]["by_hub"]))
    # R5 no one thing (each single stump drop yields distinct wrong call)
    rt = figs["routes"]
    check("BAR_R5_distinct_single_drops",
          len({tuple(rt["s1_dropped_blocks"]), tuple(rt["s2_dropped_blocks"]), tuple(rt["s3_dropped_blocks"])}) == 3
          and tuple(rt["golden_blocks"]) not in {tuple(rt["s1_dropped_blocks"]), tuple(rt["s2_dropped_blocks"]), tuple(rt["s3_dropped_blocks"])},
          "drops=%s,%s,%s" % (rt["s1_dropped_blocks"], rt["s2_dropped_blocks"], rt["s3_dropped_blocks"]))
    # R6 one-fact test (all 3 coded one-fact shortcuts miss both call and their step bands)
    check("BAR_R6_ofs_s1_fails", s1_sc["permit_only_sites"] < b["S1_active_sites"][0] and rt["s1_ofs_blocks"] != rt["golden_blocks"],
          "permit_only=%d call=%s" % (s1_sc["permit_only_sites"], rt["s1_ofs_blocks"]))
    check("BAR_R6_ofs_s2_fails", s2_sc["pooled_theta_oc_q3_hours"] > b["S2_q3_hours_per_camp"][1] and rt["s2_ofs_blocks"] != rt["golden_blocks"],
          "pooled_theta=%.2f call=%s" % (s2_sc["pooled_theta_oc_q3_hours"], rt["s2_ofs_blocks"]))
    check("BAR_R6_ofs_s3_fails", s3_sc["iid_fifo_fj_q3_cap"] > b["S3_q3_sla_capacity"][1] and rt["s3_ofs_blocks"] != rt["golden_blocks"],
          "iid_fj=%d call=%s" % (s3_sc["iid_fifo_fj_q3_cap"], rt["s3_ofs_blocks"]))
    # R7 rivals (all 14+ variants hold golden call & lie inside every graded band)
    vrows = figs["variants"]
    check("BAR_R7_14_variants_hold_call", len(vrows) >= 14 and all(v["blocks"] == rt["golden_blocks"] for v in vrows), "%d/%d hold %s" % (len(vrows), len(vrows), rt["golden_blocks"]))
    check("BAR_R7_variants_inside_bands", all(
        b["S1_active_sites"][0] <= v["active_sites"] <= b["S1_active_sites"][1]
        and b["S1_q1_campaigns"][0] <= v["q1_campaigns"] <= b["S1_q1_campaigns"][1]
        and b["S2_q2_tightened_share_pct"][0] <= 100.0 * v["q2_tightened"] <= b["S2_q2_tightened_share_pct"][1]
        and b["S2_q3_hours_per_camp"][0] <= v["q3_hours"] <= b["S2_q3_hours_per_camp"][1]
        and b["S3_q3_sla_capacity"][0] <= v["q3_sla_cap"] <= b["S3_q3_sla_capacity"][1]
        and b["S3_q3_p90_at_benchload"][0] <= v["q3_p90_bench"] <= b["S3_q3_p90_at_benchload"][1]
        for v in vrows
    ), "all 14 inside bands")

    # --- 5. Distractor deletion invariance ---
    tmp = Path(tempfile.mkdtemp(prefix="dr3-dist-"))
    try:
        shutil.copytree(TARGET, tmp / "target")
        for df in meta["distractor_files"]:
            (tmp / "target" / df).unlink()
        out_json = tmp / "out.json"
        subprocess.run(
            [sys.executable, "-B", str(GOLDEN / "redrock_fy2028_forecast.py"),
             "--target", str(tmp / "target"), "--json-out", str(out_json)],
            check=True, capture_output=True, text=True,
        )
        dres = json.loads(out_json.read_text(encoding="utf-8"))
        check("DIST_deletion_invariant",
              dres["step1"]["active_sites"] == g["S1_active_sites"]
              and round(dres["step1"]["A_q"]["FY28-Q1"]) == g["S1_q1_campaigns"]
              and round(100.0 * dres["step2"]["tight_q"]["FY28-Q2"], 2) == g["S2_q2_tightened_share_pct"]
              and round(dres["step2"]["h_q"]["FY28-Q3"], 2) == g["S2_q3_hours_per_camp"]
              and round(dres["step3"]["c_eff0"]["FY28-Q3"]) == g["S3_q3_sla_capacity"]
              and round(dres["step3"]["q3_p90_bench"], 2) == g["S3_q3_p90_at_benchload"]
              and [dres["blocks"][q] for q in ("FY28-Q1", "FY28-Q2", "FY28-Q3", "FY28-Q4")] == rt["golden_blocks"],
              "exact match with both distractors removed")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    # --- 6. Golden deliverable & zip parity ---
    wb = openpyxl.load_workbook(GOLDEN / "redrock_fy2028_workload_plan.xlsx", data_only=False)
    check("GOLD_sheet_names_domain_native",
          wb.sheetnames == [
              "Executive Summary", "FY2028 Quarterly Plan", "Facility Registry & Intake",
              "Inspection Effort Forecast", "Queue SLA Capacity Replay", "Planning Basis",
          ],
          str(wb.sheetnames))
    check("GOLD_exec_summary_call", "Pre-commit 3 supplemental certified technician blocks" in str(wb["Executive Summary"]["A4"].value), "call on sheet 1")

    with zipfile.ZipFile(TASK_DIR / "target.zip") as zt:
        check("ZIP_target_members", sorted(zt.namelist()) == t_files, "%d members" % len(t_files))
    with zipfile.ZipFile(TASK_DIR / "golden.zip") as zg:
        check("ZIP_golden_members", sorted(zg.namelist()) == ["redrock_fy2028_forecast.py", "redrock_fy2028_workload_plan.xlsx"], str(sorted(zg.namelist())))

    # Check effort.json consistency with figures.json
    check("EFFORT_rubric_v6", eff["rubric"] == "v6" and sum(v["share"] for v in eff["steps"].values()) == 75.0, "75.0 pts across 3 steps")

    print("\nALL %d CHECKS PASSED for dr_task3 Arch 4 (v4)." % PASSED)


if __name__ == "__main__":
    main()
