#!/usr/bin/env python3
"""Comprehensive concurrency-safe checks for ag_task8 Pass 3 covering SF1..SF12, anti-bypass & realism invariants, 32-combo Direct k=12 grid, PDF integrity, CSV/PPTX/XLSX, and LibreOffice live formula eval."""
import collections
import csv
import datetime as dt
import json
import os
import shutil
import subprocess
import sys
import tempfile
import zipfile
import numpy as np
import openpyxl
from pptx import Presentation
from pypdf import PdfReader

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import analysis  # noqa: E402
import core  # noqa: E402

FIGURES_PATH = os.path.join(HERE, "figures.json")
TARGET_ZIP = os.path.join(TASK_DIR, "target.zip")
GOLDEN_CSV = os.path.join(TASK_DIR, "golden", "chesapeake_persistence_funnel_2027.csv")
GOLDEN_PPTX = os.path.join(TASK_DIR, "golden", "chesapeake_adherence_briefing_2027.pptx")
GOLDEN_XLSX = os.path.join(TASK_DIR, "golden", "chesapeake_adherence_reconciliation_2027.xlsx")
SUBMISSION_MD = os.path.join(TASK_DIR, "submission.md")


def run_checks():
    with open(FIGURES_PATH, encoding="utf-8") as f:
        fig = json.load(f)

    # Extract target.zip into an isolated temp directory (concurrency-safe against parallel rebuild_twice!)
    with tempfile.TemporaryDirectory() as td_z:
        with zipfile.ZipFile(TARGET_ZIP, "r") as zf:
            zf.extractall(td_z)
        data, conf = analysis.load_conformed(td_z)
        sf_map = {p["patient_id"]: p["sf_cont"] for h in core.HUBS for p in data["patients"][h]}

        # SF11: Zero synthetic day_idx or *_flag columns in any target CSV/TSV
        for fn in os.listdir(td_z):
            if fn.endswith((".csv", ".tsv")):
                with open(os.path.join(td_z, fn), encoding="utf-8") as f:
                    hdr = f.readline().lower()
                assert "day_idx" not in hdr and "_flag" not in hdr, f"SF11 forbidden helper column in {fn}: {hdr}"

        # PDF text integrity check (every PDF must have >= 800 extracted chars -> zero blank PDFs!)
        for fn in os.listdir(td_z):
            if fn.endswith(".pdf"):
                rd = PdfReader(os.path.join(td_z, fn))
                txt = "\n".join((p.extract_text() or "") for p in rd.pages)
                assert len(txt) >= 800, f"PDF {fn} text too short ({len(txt)} chars)!"

        # Pass 3 Data Realism & Anti-Leak Invariants
        claims_by_pt = collections.defaultdict(list)
        with open(os.path.join(td_z, "pharmacy_dispense_claims_2025_2026.csv"), encoding="utf-8") as f:
            for r in csv.DictReader(f):
                claims_by_pt[r["patient_id"]].append(analysis.parse_date(r["fill_date"]))
        for pid in claims_by_pt:
            claims_by_pt[pid].sort()

        # 1. Zero EHR MAINTAIN dose reversions & zero pre-order DOSE_INCREASE early refills
        ehr_by_pt = collections.defaultdict(list)
        with open(os.path.join(td_z, "ehr_prescribing_titrations_2026.csv"), encoding="utf-8") as f:
            for r in csv.DictReader(f):
                ehr_by_pt[r["patient_id"]].append((analysis.parse_date(r["encounter_date"]), float(r["prescribed_daily_units"]), r["order_action"]))
        for pid, erows in ehr_by_pt.items():
            erows.sort()
            for i in range(1, len(erows)):
                if erows[i][2] == "MAINTAIN":
                    assert abs(erows[i][1] - erows[i - 1][1]) < 1e-6, f"EHR MAINTAIN dose reversion on {pid}"
            for ed, _, act in erows:
                if act == "DOSE_INCREASE":
                    fl = claims_by_pt[pid]
                    for j in range(1, len(fl)):
                        if fl[j] < ed:
                            assert (fl[j] - fl[j - 1]).days >= 25, f"Early refill before DOSE_INCREASE on {pid}"

        # 2. Zero ED_OBSERVATION overlapping INPATIENT_WARD, zero mid-admission outpatient fills, smooth Q4 2026 & 3..10d LOS in BOTH 2025 & 2026
        wards = collections.defaultdict(list)
        eds = collections.defaultdict(list)
        ward_los = []
        q4_wards = 0
        los25_lt12 = 0
        los26_lt12 = 0
        with open(os.path.join(td_z, "inpatient_ed_admissions_2026.csv"), encoding="utf-8") as f:
            for r in csv.DictReader(f):
                a, d = analysis.parse_date(r["admit_date"]), analysis.parse_date(r["discharge_date"])
                if r["care_setting"] == "INPATIENT_WARD":
                    los = int(r["inpatient_days"])
                    wards[r["patient_id"]].append((a, d))
                    ward_los.append(los)
                    if a >= dt.date(2026, 10, 1):
                        q4_wards += 1
                    if a.year == 2025 and los < 12:
                        los25_lt12 += 1
                    if a.year == 2026 and los < 12:
                        los26_lt12 += 1
                    for fd in claims_by_pt[r["patient_id"]]:
                        assert not (a <= fd < d), f"Mid-admission outpatient fill {fd} during [{a},{d}) on {r['patient_id']}"
                else:
                    eds[r["patient_id"]].append(a)
        assert min(ward_los) < 10 and max(ward_los) >= 30, f"Unrealistic ward LOS range: {min(ward_los)}..{max(ward_los)}"
        assert q4_wards >= 50, f"Q4 2026 INPATIENT_WARD collapse: only {q4_wards} stays"
        assert los25_lt12 >= 40 and los26_lt12 >= 40, f"LOS<12 shift defect: 2025={los25_lt12}, 2026={los26_lt12}"
        for pid, el in eds.items():
            for ed in el:
                for a, d in wards.get(pid, []):
                    assert not (a <= ed <= d), f"ED_OBSERVATION overlaps INPATIENT_WARD on {pid}"

        # 2b. Zero initiation-year structural shortcut: BOTH 2025 & 2026 initiators span sf0 & sf1 cleanly
        yr_sf = collections.Counter((claims_by_pt[pid][0].year, sf_map[pid]) for pid in sf_map)
        assert yr_sf[(2025, 0)] >= 200 and yr_sf[(2025, 1)] >= 500, f"2025 initiation imbalance: {yr_sf}"
        assert yr_sf[(2026, 0)] >= 100 and yr_sf[(2026, 1)] >= 300, f"2026 initiation shortcut leak: {yr_sf}"

        # 3. D5 labs: 0 pre-init, 0 same-day dup, 0 k > len(fills), 0 backwards k, 0 Dec 30/31 spike, 0 48.50 ceiling,
        #    smooth 7-13 ng/mL, active Dec 2026 ROUTINE_MONITORING, and k > 12 (no k<=12 hard cap!)
        seen_lab = set()
        mid_trough = 0
        daily_cnt = collections.Counter()
        rt_by_pt = collections.defaultdict(list)
        ceil_485 = 0
        rt_dec = 0
        rt_gt12 = 0
        with open(os.path.join(td_z, "drug_trough_lab_panels_2026.tsv"), encoding="utf-8") as f:
            for r in csv.DictReader(f, delimiter="\t"):
                pid = r["patient_id"]
                ld = analysis.parse_date(r["collection_date"])
                k = int(r["fill_streak_num"])
                tv = float(r["trough_level_ng_ml"])
                assert ld >= claims_by_pt[pid][0], f"Pre-initiation lab on {pid}"
                assert (pid, ld) not in seen_lab, f"Same-day duplicate lab on {pid} {ld}"
                seen_lab.add((pid, ld))
                assert k <= len(claims_by_pt[pid]), f"Lab fill_streak_num={k} > claims={len(claims_by_pt[pid])} on {pid}"
                if r["lab_context"] == "ROUTINE_MONITORING":
                    rt_by_pt[pid].append((ld, k))
                    if ld >= dt.date(2026, 12, 1):
                        rt_dec += 1
                    if k > 12:
                        rt_gt12 += 1
                daily_cnt[ld] += 1
                if abs(tv - 48.5) < 1e-6:
                    ceil_485 += 1
                if 7.0 <= tv <= 13.0:
                    mid_trough += 1
        assert mid_trough >= 300, f"Trough dead zone around 10.0 ng/mL (only {mid_trough} draws in [7,13])"
        assert ceil_485 <= 3, f"Hard 48.50 ng/mL ceiling pileup detected ({ceil_485} rows)"
        assert daily_cnt[dt.date(2026, 12, 30)] <= 60 and daily_cnt[dt.date(2026, 12, 31)] <= 60, "Year-end lab clamping pileup!"
        assert rt_dec >= 150 and rt_gt12 >= 200, f"ROUTINE_MONITORING collapse/cap defect: Dec2026={rt_dec}, k>12={rt_gt12}"
        for pid, lst in rt_by_pt.items():
            lst.sort()
            for i in range(1, len(lst)):
                assert lst[i][1] >= lst[i - 1][1], f"Backwards fill_streak_num on {pid}: {lst}"

        # 4. D4a outreach: pure operational columns, 0 contact > reinit, 0 CLAIMS_60D_GAP literal mismatch, 0 dead zone, 0 Dec 27 pileup!
        import pack as _pack_mod
        re_sf0, re_sf1 = collections.Counter(), collections.Counter()
        trig_sf = collections.Counter()
        out_daily = collections.Counter()
        no_dates = []
        with open(os.path.join(td_z, "post_gap_outreach_register_2026.csv"), encoding="utf-8") as f:
            rd = csv.DictReader(f)
            assert "observed_spell_days" not in rd.fieldnames and "available_followup_days" not in rd.fieldnames, "Helper survival columns leaked in D4a!"
            for r in rd:
                ad = analysis.parse_date(r["alert_date"])
                assert ad.year == 2026, f"Non-2026 alert_date in D4a: {ad}"
                out_daily[ad] += 1
                if r["reinitiated_in_window"] == "NO":
                    no_dates.append(ad)
                if r["ticket_trigger"] == "CLAIMS_60D_GAP":
                    lit_al = _pack_mod._first_claims_60d_alert(claims_by_pt[r["patient_id"]], dt.date(2026, 12, 31))
                    assert lit_al == ad, f"CLAIMS_60D_GAP alert_date mismatch on {r['patient_id']}: file={ad} vs claims={lit_al}"
                if r["reinitiated_in_window"] == "YES" and r["contact_date"]:
                    assert analysis.parse_date(r["contact_date"]) <= analysis.parse_date(r["reinitiation_date"]), f"contact > reinit on {r['patient_id']}"
                trig_sf[(r["ticket_trigger"], sf_map[r["patient_id"]])] += 1
                if sf_map[r["patient_id"]] == 0:
                    re_sf0[r["reinitiated_in_window"]] += 1
                else:
                    re_sf1[r["reinitiated_in_window"]] += 1
        assert re_sf0["YES"] > 0 and re_sf0["NO"] > 0 and re_sf1["YES"] > 0 and re_sf1["NO"] > 0, "D4a lacks YES/NO overlap across sf0 and sf1!"
        assert trig_sf[("CLINIC_REFERRAL", 0)] >= 40 and trig_sf[("CLINIC_REFERRAL", 1)] >= 40, f"ticket_trigger imbalance: {trig_sf}"
        assert out_daily[dt.date(2026, 12, 27)] <= 25 and out_daily[dt.date(2026, 12, 29)] >= 3 and out_daily[dt.date(2026, 12, 30)] >= 3, "Year-end outreach clamp defect!"
        no_dates.sort()
        max_no_gap = max((no_dates[i] - no_dates[i - 1]).days for i in range(1, len(no_dates)))
        assert max_no_gap <= 14, f"Synthetic NO dead zone in D4a: {max_no_gap} days"

        # 5. D4b autorefill JSON: zero sf_cont==0 -> 3 partition leak & 0 RTS on MANUAL patients
        with open(os.path.join(td_z, "autorefill_rts_log_2026.json"), encoding="utf-8") as f:
            ar_recs = json.load(f)["records"]
        s0_vals = {r["consecutive_auto_fills"] for r in ar_recs if r["auto_refill_status"] == "ENROLLED" and sf_map[r["patient_id"]] == 0}
        s1_vals = {r["consecutive_auto_fills"] for r in ar_recs if r["auto_refill_status"] == "ENROLLED" and sf_map[r["patient_id"]] == 1}
        assert len(s0_vals) >= 6 and len(s0_vals & s1_vals) >= 5, f"D4b consecutive_auto_fills partition leak: sf0={s0_vals}"
        assert all(r["rts_events"] == 0 for r in ar_recs if r["auto_refill_status"] == "MANUAL"), "MANUAL patient has nonzero carrier RTS!"

        # 6. Direct k=12 (all 4 p_man definitions) x all 8 S2 survival models: 0 tier flips!
        c1_g, _, _ = core.fit_s1_golden(data)
        labs = data["lab_panels"]
        pm_all = float(np.mean([r["trough_pos"] for r in labs if r["is_auto"] == 0]))
        pm_comm = float(np.mean([r["trough_pos"] for r in labs if r["is_auto"] == 0 and r["hub"] in ("SALI-SHR", "HAGE-WST")]))
        pm_sf1 = float(np.mean([r["trough_pos"] for r in labs if r["is_auto"] == 0 and r["sf_cont"] == 1]))
        pm_hub = {h: float(np.mean([r["trough_pos"] for r in labs if r["is_auto"] == 0 and r["hub"] == h])) for h in core.HUBS}
        s2_fits = {m: core.fit_s2_golden(data, model=m)[0] for m in ["weibull", "exp", "loglogistic", "lognormal", "cox_breslow", "km_stratum", "km_hub", "early_logit"]}
        t_fn = lambda v: "Star Bonus Eligible" if v >= 76.0 else ("Standard Network Tier" if v >= 62.0 else "Remediation Required")
        for pm_fn in [lambda h: pm_all, lambda h: pm_comm, lambda h: pm_sf1, lambda h: pm_hub[h]]:
            c3d = {
                h: 100.0 * float(np.mean([p["sf_cont"] * p["is_auto"] for p in data["patients"][h]])) * max(
                    0.0, 1.0 - float(np.mean([r["trough_pos"] for r in labs if r["hub"] == h and r["is_auto"] == 1 and r["streak_k"] == 12])) / pm_fn(h)
                )
                for h in core.HUBS
            }
            for sm, c2m in s2_fits.items():
                mm, _ = core.assemble(c1_g, c2m, c3d)
                for h in core.HUBS:
                    assert t_fn(mm[h]) == fig["tiers"][h], f"Direct k=12 flip on {h} under {sm}: {mm[h]:.2f}%"

    # SF1: Clinical persistence funnel identity C1 + C2 - C3
    for h in core.HUBS:
        r = fig["hubs"][h]
        calc = r["c1_stockflow_pct"] + r["c2_reinit_pct"] - r["c3_phantom_pct"]
        assert abs(calc - r["true_persist_pct"]) < 1e-6, f"SF1 funnel mismatch on {h}"

    # SF2, SF3, SF4: All 31 specification variants hold exact call & land inside Cartesian bands
    assert len(fig["variants"]) == 31, f"SF2/SF3/SF4 expected 31 variants, got {len(fig['variants'])}"
    for vname, vobj in fig["variants"].items():
        assert vobj["tiers"] == fig["tiers"], f"SF2/SF3/SF4 tier flip on {vname}"
        for fid, val in vobj["figs"].items():
            lo, hi = fig["bands"][fid]
            assert lo - 1e-6 <= val <= hi + 1e-6, f"SF2/SF3/SF4 {vname} {fid}={val} outside [{lo},{hi}]"

    # SF5 & SF6: 180-day recovery horizon & Fill-12 excess non-consumption beat shortcuts on F2 & F3
    assert fig["falsification"]["F2_golden_pp"] < fig["falsification"]["F2_pooled_pp"] / 3.0, "SF5 F2 separation"
    assert fig["falsification"]["F3_golden_pp"] < fig["falsification"]["F3_flat_pp"] / 2.0, "SF6 F3 separation"

    # SF7: Mail-order minus Salisbury Shore spread identity
    exp_sp = 0.5 * (fig["hubs"]["ROCK-MET"]["c3_phantom_pct"] + fig["hubs"]["BALT-CEN"]["c3_phantom_pct"]) - fig["hubs"]["SALI-SHR"]["c3_phantom_pct"]
    assert abs(exp_sp - fig["golden"]["C3_mailorder_phantom_spread_pct"]) < 1e-6, "SF7 spread mismatch"

    # SF8: Exact 4,200 initiated patient cohort reconciliation + anti-bypass invariants
    assert conf["total_patients_4200"] == 4200 and conf["d4b_autorefill_patients"] == 4200, "SF8 patient count"
    for h in core.HUBS:
        assert fig["hubs"][h]["n_patients"] == core.HUB_PARAMS[h]["n_patients"], f"SF8 hub patient count {h}"
    assert conf["d4a_false_claims_alerts"] >= 400, f"Anti-bypass invariant failed: only {conf['d4a_false_claims_alerts']} false claims alerts!"
    assert conf["d3_ed_visits"] >= 300, f"Expected >= 300 ED_OBSERVATION visits, got {conf['d3_ed_visits']}"

    # SF9 & SF10: Legacy MD- codes resolved and superseded DRAFT_2026 rows excluded
    assert conf["d1_legacy_q1"] > 1000 and conf["d6_active_hubs"] == 7 and conf["d6_drafts_excluded"] == 4, "SF9/SF10 Layer 1"

    # SF12: Zero straddling bands against [62.0, 76.0] & 0 flips across 6 stream perturbations
    for h in core.HUBS:
        lo, hi = fig["hubs"][h]["band"]
        assert not (lo < 62.0 < hi) and not (lo < 76.0 < hi), f"SF12 straddling band on {h}: [{lo},{hi}]"
    for pn, po in fig["perturbations"].items():
        assert po["n_flips"] == 0, f"SF12 perturbation flip on {pn}"

    # CSV & PPTX checks
    with open(GOLDEN_CSV, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == 8, f"Expected 8 rows in CSV (7 hubs + NETWORK), got {len(rows)}"
    prs = Presentation(GOLDEN_PPTX)
    assert len(prs.slides) == 5, f"Expected 5 slides in PPTX, got {len(prs.slides)}"

    # Submission text hygiene
    with open(SUBMISSION_MD, encoding="utf-8") as f:
        sub = f.read()
    assert "\u2014" not in sub and "\u2013" not in sub, "Em/en dash in submission.md"

    # LibreOffice Calc live formula evaluation on golden workbook (isolated user profile!)
    with tempfile.TemporaryDirectory() as td:
        out_dir = os.path.join(td, "out")
        lo_prof = os.path.join(td, "lo_profile")
        os.makedirs(out_dir, exist_ok=True)
        os.makedirs(lo_prof, exist_ok=True)
        tmp_in = os.path.join(td, "in.xlsx")
        shutil.copy2(GOLDEN_XLSX, tmp_in)
        subprocess.run(
            [
                "libreoffice",
                f"-env:UserInstallation=file://{lo_prof}",
                "--headless", "--convert-to", "xlsx", "--outdir", out_dir, tmp_in,
            ],
            check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
        )
        eval_wb = openpyxl.load_workbook(os.path.join(out_dir, "in.xlsx"), data_only=True)
        form_wb = openpyxl.load_workbook(GOLDEN_XLSX, data_only=False)
        n_formulas = 0
        for sh in form_wb.sheetnames:
            ws_f = form_wb[sh]
            ws_v = eval_wb[sh]
            for row in ws_f.iter_rows():
                for cell in row:
                    if isinstance(cell.value, str) and cell.value.startswith("="):
                        n_formulas += 1
                        val = ws_v[cell.coordinate].value
                        assert val is not None, f"Null formula eval at {sh}!{cell.coordinate}"
                        if isinstance(val, str):
                            for bad in ("#REF!", "#NAME?", "#VALUE!", "#DIV/0!", "#N/A", "Err:"):
                                assert bad not in val, f"Formula error {val} at {sh}!{cell.coordinate}"
        ws1 = eval_wb["1_Executive_Summary"]
        assert abs(float(ws1["H13"].value) - fig["golden"]["A_network_persistence_pct"]) < 0.05
        assert abs(float(ws1["K13"].value) - fig["golden"]["A_network_persistent_patients"]) < 1.0
        assert abs(float(ws1["C17"].value) - fig["golden"]["C1_annapolis_stockflow_pct"]) < 0.05
        assert abs(float(ws1["C18"].value) - fig["golden"]["C2_frederick_reinit_pct"]) < 0.05
        assert abs(float(ws1["C19"].value) - fig["golden"]["C3_mailorder_phantom_spread_pct"]) < 0.05
        ws6 = eval_wb["6_Variant_Sensitivity"]
        r_blo = 5 + len(fig["variants"])
        assert ws6[f"P{r_blo}"].value == "31/31", f"Expected 31/31 on Tab 6 P{r_blo}, got {ws6[f'P{r_blo}'].value}"
        assert n_formulas >= 70, f"Too few live formulas: {n_formulas}"

    print(
        f"PASS ag_task8 Pass 4 checks.py: SF1..SF12 + 0 mid-adm fills + 0 CLAIMS_60D mismatches + 0 dead zones + 2025/2026 overlap + Q4 wards + k>12 routine labs + 32 Direct-k12 combos + 3 PDFs verified, "
        f"0 straddling bands, 31/31 variants, 6/6 perturbations, CSV/5-slide PPTX, {n_formulas} LibreOffice live formulas OK."
    )


if __name__ == "__main__":
    run_checks()
