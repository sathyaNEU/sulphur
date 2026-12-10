#!/usr/bin/env python3
"""Comprehensive end-to-end assertion suite for ag_task5 v5 (SF1-SF13, H9, H16, relational integrity, LibreOffice Calc)."""
import csv
import datetime as dt
import json
import os
import re
import subprocess
import sys
import tempfile

import openpyxl

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
sys.path.insert(0, HERE)

import analysis  # noqa: E402
import core  # noqa: E402

TARGET_DIR = os.path.join(TASK_DIR, "target")
GOLDEN_XLSX = os.path.join(TASK_DIR, "golden", "lpa_ergonomic_redesign_2027.xlsx")
FIGURES_PATH = os.path.join(HERE, "figures.json")
SUB_PATH = os.path.join(TASK_DIR, "submission.md")
PROMPT_PATH = os.path.join(TASK_DIR, "prompt.txt")
DESIGN_PATH = os.path.join(TASK_DIR, "DESIGN_NOTE.md")


def run_checks():
    fig = json.load(open(FIGURES_PATH, encoding="utf-8"))
    res = analysis.run_all(TARGET_DIR)
    _, aux = core.build_spec(core.SEED)

    # 1. Tight reproduction of core.py from blind target/ analysis
    for c in core.CELLS:
        assert abs(res["s1_gold"][c] - aux["e1"]["golden"][c]) < 0.08, f"S1 drift {c}: {res['s1_gold'][c]} vs {aux['e1']['golden'][c]}"
        assert abs(res["s2_gold"][c] - aux["e2"]["golden"][c]) < 0.05, f"S2 drift {c}: {res['s2_gold'][c]} vs {aux['e2']['golden'][c]}"
        assert abs(res["s3_gold"][c] - aux["e3"]["golden"][c]) < 0.25, f"S3 drift {c}: {res['s3_gold'][c]} vs {aux['e3']['golden'][c]}"
        assert abs(res["gold_tot"][c] - aux["gold_tot"][c]) < 0.25, f"Total drift {c}: {res['gold_tot'][c]} vs {aux['gold_tot'][c]}"
        assert (res["gold_tot"][c] >= core.THRESHOLD_RATE) == (aux["gold_tot"][c] >= core.THRESHOLD_RATE), f"Call drift {c}"

    # 2. SF1-SF13 semantic fork assertions
    ctrl = res["data"]["controls"]
    assert ctrl["cells_count"] == 7 and ctrl["total_planned_hours_2027"] == 451200.0  # SF1
    assert ctrl["draft_projects_dropped"] == 3 and ctrl["draft_weekly_rows_dropped"] == 156  # SF2
    assert fig["min_margin_val"] >= 1.40 and fig["min_channel_lead"] >= 5.00  # SF3

    gold_tiers = {c: (res["gold_tot"][c] >= analysis.THRESHOLD_RATE) for c in core.CELLS}
    gold_ch = res["gold_channels"]

    # SF4 & SF5: All 13 blind Step 1 CR variants (including linear batch-mix + lock) convergent with 0 flips
    for vk in (
        "V_S1_gold_joint_cr", "V_S1_sep_union", "V_S1_chapman_cr", "V_S1_logit_cap",
        "V_S1_clinic_anchored", "V_S1_ehs_offset", "V_S1_ht_weighted", "V_S1_rec2526",
        "V_S1_sev_invariance", "V_S1_lin_lock_cr", "V_S1_off_group_cr",
        "V_S1_linear_mix_cr", "V_S1_linear_mix_sep",
    ):
        v = res["variants"][vk]
        v_tiers = {c: (v["tot"][c] >= analysis.THRESHOLD_RATE) for c in core.CELLS}
        assert v_tiers == gold_tiers, f"SF4/SF5 tier flip in {vk}"  # SF4, SF5
        for c in core.CELLS:
            if v_tiers[c]:
                assert analysis.primary_channel(v["s1"][c], v["s2"][c], v["s3"][c]) == gold_ch[c], f"SF4/SF5 ch flip {vk} {c}"

    # SF6 & SF7: All 16 additional blind Step 2 attrition & learning-curve variants convergent
    for vk in (
        "V_S2_badge_exit_km", "V_S2_badge_km_eom", "V_S2_badge_km_24m",
        "V_S2_joint_surv_exit", "V_S2_joint_surv_eom", "V_S2_power_curve",
        "V_S2_spline_curve", "V_S2_mono_spline", "V_S2_clamped_spline", "V_S2_step_bins", "V_S2_huber_curve",
        "V_S2_end_of_month_exit", "V_S2_recent_24m", "V_S2_rec24_consistent", "V_S2_cell_fe_exp", "V_S2_km24_cell_fe",
    ):
        v = res["variants"][vk]
        v_tiers = {c: (v["tot"][c] >= analysis.THRESHOLD_RATE) for c in core.CELLS}
        assert v_tiers == gold_tiers, f"SF6/SF7 tier flip in {vk}"  # SF6, SF7

    # SF8: Pre-2024 cell shift cadences realistic (15..23.5 shifts/mo)
    for c, spm in res["data"]["s2_cell_spm"].items():
        assert 15.0 <= spm <= 23.5, f"SF8 cadence out of bounds {c}: {spm}"  # SF8

    # SF9 & SF10: All 11 additional blind Step 3 wear & convex/piecewise dose-response variants convergent
    for vk in (
        "V_S3_quad_wear", "V_S3_cubic_wear", "V_S3_binned_wear",
        "V_S3_quad_hinge", "V_S3_softplus", "V_S3_a8_spline", "V_S3_binned_a8",
        "V_S3_rec2526", "V_S3_fixed_iso_250", "V_S3_daily_eval", "V_S3_piecewise_90d",
    ):
        v = res["variants"][vk]
        v_tiers = {c: (v["tot"][c] >= analysis.THRESHOLD_RATE) for c in core.CELLS}
        assert v_tiers == gold_tiers, f"SF9/SF10 tier flip in {vk}"  # SF9, SF10

    # SF11: Exact duplicate replays dropped (195 MES, 215 badge)
    assert ctrl["mes_dups_dropped"] == 195 and ctrl["badge_dups_dropped"] == 215  # SF11

    # SF12: Exactly 3 unlabelled Swedish industrial distractors present in 19-file pack
    distractors = {
        "plant_compressed_air_telemetry_2026.csv",
        "gothenburg_warehouse_pallet_shipments_2026.xlsx",
        "LPA_Facility_Energy_Audit_2026.pdf",
    }
    target_files = set(os.listdir(TARGET_DIR))
    assert distractors.issubset(target_files) and len(target_files) == 19  # SF12

    # SF13: MES hours reconcile 1:1 with badge shift hours; PREVENTIVE_OVERHAUL R^2 >> routine R^2
    assert 0.9999 <= ctrl["mes_to_badge_hours_ratio"] <= 1.0001, f"SF13 ratio drift: {ctrl['mes_to_badge_hours_ratio']}"  # SF13
    assert res["s3_meta"]["r2_wear_ov"] > 0.85 and res["s3_meta"]["r2_wear_ov"] > res["s3_meta"]["r2_wear_any_wo"] + 0.35  # SF13

    # 3. Full Cartesian (2,652 combos) & +/-5% perturbations have 0 flips (designations + primary channels!)
    assert res["cartesian"]["n_combos"] == 2652 and res["cartesian"]["n_flips"] == 0 and res["cartesian"]["n_channel_flips"] == 0, f"Cartesian flips: {res['cartesian']}"
    assert fig["perturbations_5pct"]["n_flips"] == 0, f"Perturbation flips: {fig['perturbations_5pct']}"
    assert len(set(fig["redesign_primary_channels"].values())) == 3, f"Expected all 3 primary channels represented: {fig['redesign_primary_channels']}"

    # 4. Operational realism & strict cross-file relational integrity
    certs = {}
    for r in csv.DictReader(open(os.path.join(TARGET_DIR, "training_qualification_register_2026.csv"), encoding="utf-8")):
        cd = dt.date.fromisoformat(r["cert_issue_date"])
        assert cd.weekday() < 5 and cd not in core.SE_SHUTDOWNS, f"Non-workday cert_issue_date: {r}"
        certs[r["operator_id"]] = cd

    shift_dates_by_op = {}
    with open(os.path.join(TARGET_DIR, "badge_shift_attendance_log_2024_2026.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            oid = r["operator_id"]
            sd = dt.date.fromisoformat(r["shift_date"])
            assert oid in certs, f"Badge operator missing from cert register: {oid}"
            assert sd >= certs[oid], f"Pre-certification shift for {oid}: {sd} < {certs[oid]}"
            shift_dates_by_op.setdefault(oid, set()).add(r["shift_date"])

    with open(os.path.join(TARGET_DIR, "qa_assembly_defect_log_2024_2026.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            assert r["defect_date"] in shift_dates_by_op[r["operator_id"]], f"QA defect on unworked shift: {r}"

    # EHS & Clinic acute MSD linkage integrity (no accidental cross-match collisions; all operators certified)
    ehs_keys = set()
    with open(os.path.join(TARGET_DIR, "ehs_ergonomic_incident_log_2024_2026.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            oid = r["operator_id"].strip()
            assert oid in certs, f"EHS operator missing from cert register: {r}"
            k = (oid, r["incident_date"].strip())
            assert k not in ehs_keys, f"Duplicate EHS (operator, date): {k}"
            ehs_keys.add(k)

    clinic_acute_keys = set()
    with open(os.path.join(TARGET_DIR, "occupational_clinic_referrals_2024_2026.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            oid = r["operator_id"].strip()
            assert oid in certs, f"Clinic operator missing from cert register: {r}"
            if r["reason_code"] == "ERGONOMIC_MUSCULOSKELETAL" and r["visit_type"] == "INITIAL_ACUTE":
                assert r["visit_date"] == r["onset_date"], f"Acute clinic visit_date != onset_date: {r}"
                k = (oid, r["onset_date"].strip())
                assert k not in clinic_acute_keys, f"Duplicate acute clinic (operator, onset_date): {k}"
                clinic_acute_keys.add(k)

    # Zero helper/giveaway column names in CSV headers
    banned_cols = {"lock_band", "officer_tier", "strictness", "days_since_overhaul", "check_reason", "campaign_flag", "a8_dose", "cum_shifts"}
    for fn in target_files:
        if fn.endswith(".csv"):
            hdr = next(csv.reader(open(os.path.join(TARGET_DIR, fn), encoding="utf-8")))
            assert not (set(hdr) & banned_cols), f"Giveaway column in {fn}: {set(hdr) & banned_cols}"

    # 5. H9 check: no readme, dictionary, manifest, extract_note in target/
    banned_re = re.compile(r"(readme|dictionary|codebook|field_?note|manifest|extract_note|glossary)", re.I)
    for fn in target_files:
        assert not banned_re.search(fn), f"H9 banned file name: {fn}"

    # 6. H16 check: every historical CSV has max ISO date <= 2026-12-31
    hist_csvs = [
        "plant_safety_calendar_2024_2026.csv",
        "ehs_officer_roster_2024_2026.csv",
        "mes_batch_run_log_2024_2026.csv",
        "ehs_ergonomic_incident_log_2024_2026.csv",
        "occupational_clinic_referrals_2024_2026.csv",
        "training_qualification_register_2026.csv",
        "badge_shift_attendance_log_2024_2026.csv",
        "qa_assembly_defect_log_2024_2026.csv",
        "tool_maintenance_work_orders_2024_2026.csv",
        "tool_vibration_spot_checks_2024_2026.csv",
        "tool_vibration_incident_log_2024_2026.csv",
        "plant_compressed_air_telemetry_2026.csv",
    ]
    date_re = re.compile(r"\b20\d{2}-\d{2}-\d{2}\b")
    for fn in hist_csvs:
        txt = open(os.path.join(TARGET_DIR, fn), encoding="utf-8").read()
        dates = date_re.findall(txt)
        assert dates and max(dates) <= "2026-12-31", f"H16 future date in {fn}: {max(dates) if dates else None}"

    # 7. Zero em/en dashes in prompt.txt, submission.md, DESIGN_NOTE.md
    for pth in (PROMPT_PATH, SUB_PATH, DESIGN_PATH):
        t = open(pth, encoding="utf-8").read()
        assert "\u2014" not in t and "\u2013" not in t, f"Em/en dash found in {pth}"

    # 8. LibreOffice Calc live formula evaluation on golden workbook
    wb_f = openpyxl.load_workbook(GOLDEN_XLSX, data_only=False)
    n_formulas = 0
    for ws in wb_f.worksheets:
        for row in ws.iter_rows():
            for cell in row:
                if isinstance(cell.value, str) and cell.value.startswith("="):
                    n_formulas += 1
    assert n_formulas >= 1500, f"Expected >= 1500 formulas (including 364 live weekly A(8) rows), got {n_formulas}"

    with tempfile.TemporaryDirectory(prefix="calc_ag5_") as td:
        subprocess.run(
            ["libreoffice", "--headless", "--convert-to", "xlsx", "--outdir", td, GOLDEN_XLSX],
            check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
        )
        calc_path = os.path.join(td, os.path.basename(GOLDEN_XLSX))
        wb_v = openpyxl.load_workbook(calc_path, data_only=True)
        for ws in wb_v.worksheets:
            for row in ws.iter_rows(values_only=True):
                for val in row:
                    if isinstance(val, str):
                        assert not val.startswith(("#REF!", "#DIV/0!", "#VALUE!", "#NAME?", "#N/A", "Err:")), (
                            f"Excel formula error in {ws.title}: {val}"
                        )
        ws_exec = wb_v["Executive_Summary"]
        for i, c in enumerate(fig["desc_order"]):
            r = 7 + i
            rec = fig["cells"][c]
            v_s1 = float(ws_exec.cell(row=r, column=3).value)
            v_s2 = float(ws_exec.cell(row=r, column=4).value)
            v_s3 = float(ws_exec.cell(row=r, column=5).value)
            v_tot = float(ws_exec.cell(row=r, column=6).value)
            v_des = str(ws_exec.cell(row=r, column=9).value)
            v_pch = str(ws_exec.cell(row=r, column=10).value)
            assert abs(v_s1 - rec["s1_msd_exact"]) < 0.01, f"Calc S1 mismatch {c}: {v_s1} vs {rec['s1_msd_exact']}"
            assert abs(v_s2 - rec["s2_cog_exact"]) < 0.01, f"Calc S2 mismatch {c}: {v_s2} vs {rec['s2_cog_exact']}"
            assert abs(v_s3 - rec["s3_vib_exact"]) < 0.01, f"Calc S3 mismatch {c}: {v_s3} vs {rec['s3_vib_exact']}"
            assert abs(v_tot - rec["total_risk_exact"]) < 0.01, f"Calc Tot mismatch {c}: {v_tot} vs {rec['total_risk_exact']}"
            assert v_des == rec["designation"], f"Calc designation mismatch {c}: {v_des} vs {rec['designation']}"
            assert v_pch == rec["primary_channel"], f"Calc primary channel mismatch {c}: {v_pch} vs {rec['primary_channel']}"

    print(
        f"CHECKS PASS (core match, SF1-SF13, 0/{res['cartesian']['n_combos']} Cartesian tier & channel flips, "
        f"0/6 +/-5% pert, all 3 primary channels, 100% relational integrity, H9, H16, 0 dashes, {n_formulas} Calc-verified Excel formulas)."
    )


if __name__ == "__main__":
    run_checks()
