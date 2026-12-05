#!/usr/bin/env python3
"""Read ag_task8/target/ from scratch, run literal patient-day pill stock-flow replay on D1+D2+D3+D6, and build conformed data dict (Pass 3)."""
import csv
import datetime as dt
import json
import os
import sys
import numpy as np
import openpyxl

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import core  # noqa: E402

TARGET_DIR = os.path.join(os.path.dirname(HERE), "target")
CUTOFF_DATE = dt.date(2026, 12, 31)


def parse_date(s: str) -> dt.date:
    s = s.strip()
    if "/" in s:
        return dt.datetime.strptime(s, "%m/%d/%Y").date()
    return dt.datetime.strptime(s, "%Y-%m-%d").date()


def replay_patient_daily_stockflow(fills, ehr_all_rows, hosp_stays, init_dose, cutoff=CUTOFF_DATE):
    """Exact literal day-by-day pill balance simulation from Fill 1 through cutoff using ALL EHR rows chronologically!

    Returns:
      max_phys_gap: maximum consecutive days with 0 pills on hand (physical stock-flow gap)
      max_raw_gap: maximum consecutive days with 0 nominal claims days-supply (30d/fill, no EHR/hosp)
      max_hosp_only_gap: maximum consecutive days with 0 pills accounting for inpatient stays only (constant init_dose/day)
    """
    fills = sorted(fills, key=lambda x: x[0])
    f1_d = fills[0][0]
    n_days = (cutoff - f1_d).days + 1

    disp_units = {}
    disp_nom_days = {}
    for fd, units, nom_d in fills:
        off = (fd - f1_d).days
        if 0 <= off < n_days:
            disp_units[off] = disp_units.get(off, 0.0) + float(units)
            disp_nom_days[off] = disp_nom_days.get(off, 0) + int(nom_d)

    # Replay EVERY chronological EHR encounter (including MAINTAIN!) — guaranteed identical to action-filtered replay!
    dose_changes = {}
    for ed, dval in sorted(ehr_all_rows, key=lambda x: x[0]):
        off = (ed - f1_d).days
        dose_changes[max(0, off)] = float(dval)

    # Strictly INPATIENT_WARD pause days (NOT ED_OBSERVATION!)
    paused = set()
    for adm_d, dis_d in hosp_stays:
        a_off = (adm_d - f1_d).days
        d_off = (dis_d - f1_d).days
        for dd in range(max(0, a_off), min(n_days, d_off)):
            paused.add(dd)

    # 1. Exact physical daily pill balance (dispensed units + chronological EHR dose + INPATIENT_WARD pause)
    pills = 0.0
    dose = float(init_dose)
    cur_gap = 0
    max_phys_gap = 0
    for d in range(n_days):
        if d in dose_changes:
            dose = dose_changes[d]
        if d in disp_units:
            pills += disp_units[d]
        if d in paused:
            cur_gap = 0
            continue
        if pills >= dose - 1e-9:
            pills -= dose
            cur_gap = 0
        elif pills > 1e-9:
            pills = 0.0
            cur_gap = 0
        else:
            cur_gap += 1
            if cur_gap > max_phys_gap:
                max_phys_gap = cur_gap

    # 2. Raw claims 30-day supply gap (no EHR dose change, no hospital pause)
    raw_rem = 0.0
    cur_raw = 0
    max_raw_gap = 0
    for d in range(n_days):
        if d in disp_nom_days:
            raw_rem += disp_nom_days[d]
        if raw_rem >= 1.0 - 1e-9:
            raw_rem -= 1.0
            cur_raw = 0
        else:
            cur_raw += 1
            if cur_raw > max_raw_gap:
                max_raw_gap = cur_raw

    # 3. Hospital-only pill balance (constant init_dose/day + INPATIENT_WARD pause, ignoring EHR dose titrations!)
    hpills = 0.0
    cur_hg = 0
    max_hosp_only_gap = 0
    for d in range(n_days):
        if d in disp_units:
            hpills += disp_units[d]
        if d in paused:
            cur_hg = 0
            continue
        if hpills >= init_dose - 1e-9:
            hpills -= init_dose
            cur_hg = 0
        else:
            hpills = 0.0
            cur_hg += 1
            if cur_hg > max_hosp_only_gap:
                max_hosp_only_gap = cur_hg

    return max_phys_gap, max_raw_gap, max_hosp_only_gap


def load_conformed(target_dir=TARGET_DIR):
    """Parse all 6 production datasets directly from disk and run literal patient-day stock-flow replay."""
    # 1. Crosswalk
    xwalk = {}
    with open(os.path.join(target_dir, "hub_code_crosswalk.csv"), newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            xwalk[r["legacy_branch_code"]] = r["hub_id"]
            xwalk[r["hub_id"]] = r["hub_id"]

    # 2. D6: ndc_dosing_payer_schedule.xlsx
    wb = openpyxl.load_workbook(os.path.join(target_dir, "ndc_dosing_payer_schedule.xlsx"), data_only=True)
    ws1 = wb["Hub_Payer_Schedule_2027"]
    h1 = [c.value for c in ws1[1]]
    active_hubs = {}
    n_drafts = 0
    for row in ws1.iter_rows(min_row=2, values_only=True):
        d = dict(zip(h1, row))
        if d["schedule_status"] == "ACTIVE":
            active_hubs[d["hub_id"]] = d
        else:
            n_drafts += 1

    ws2 = wb["NDC_Dosing_Schedule"]
    h2 = [c.value for c in ws2[1]]
    ndc_init_dose = {}
    for row in ws2.iter_rows(min_row=2, values_only=True):
        d = dict(zip(h2, row))
        if d["schedule_status"] == "ACTIVE":
            ndc_init_dose[d["ndc_code"]] = float(d["standard_daily_units"])

    # 3. D4b: autorefill_rts_log_2026.json
    with open(os.path.join(target_dir, "autorefill_rts_log_2026.json"), encoding="utf-8") as f:
        ar_obj = json.load(f)
    auto_map = {r["patient_id"]: (1 if r["auto_refill_status"] == "ENROLLED" else 0) for r in ar_obj["records"]}
    pt_hub = {r["patient_id"]: r["hub_id"] for r in ar_obj["records"]}

    # 4. D1: pharmacy_dispense_claims_2025_2026.csv
    pt_fills = {}
    pt_ndc = {}
    n_claims = 0
    n_legacy_d1 = 0
    with open(os.path.join(target_dir, "pharmacy_dispense_claims_2025_2026.csv"), newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            n_claims += 1
            if r["branch_code"].startswith("MD-"):
                n_legacy_d1 += 1
            pid = r["patient_id"]
            pt_ndc[pid] = r["ndc_code"]
            pt_fills.setdefault(pid, []).append((parse_date(r["fill_date"]), float(r["units_dispensed"]), int(r["days_supply_billed"])))

    # 5. D2: ehr_prescribing_titrations_2026.csv (READ ALL ROWS including MAINTAIN!)
    pt_ehr_all = {}
    n_ehr = 0
    with open(os.path.join(target_dir, "ehr_prescribing_titrations_2026.csv"), newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            n_ehr += 1
            pt_ehr_all.setdefault(r["patient_id"], []).append((parse_date(r["encounter_date"]), float(r["prescribed_daily_units"])))

    # 6. D3: inpatient_ed_admissions_2026.csv (strictly INPATIENT_WARD pauses; ignore 0-day ED_OBSERVATION!)
    pt_hosp = {}
    n_hosp_ward = 0
    n_ed_obs = 0
    with open(os.path.join(target_dir, "inpatient_ed_admissions_2026.csv"), newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["care_setting"] == "INPATIENT_WARD":
                n_hosp_ward += 1
                pt_hosp.setdefault(r["patient_id"], []).append((parse_date(r["admit_date"]), parse_date(r["discharge_date"])))
            else:
                n_ed_obs += 1

    # 7. D4a: post_gap_outreach_register_2026.csv (compute fu_days & obs_time directly from real operational dates!)
    outreach_map = {}
    n_outreach_total = 0
    with open(os.path.join(target_dir, "post_gap_outreach_register_2026.csv"), newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            n_outreach_total += 1
            pid = r["patient_id"]
            h = xwalk[r["branch_code"]]
            ad = parse_date(r["alert_date"])
            fu_days = float(min(180, (CUTOFF_DATE - ad).days))
            ev = 1 if r["reinitiated_in_window"] == "YES" else 0
            if ev == 1:
                rd = parse_date(r["reinitiation_date"])
                obs_time = float((rd - ad).days)
            else:
                obs_time = fu_days
            outreach_map[pid] = {
                "hub": h,
                "outreach": 1 if r["navigator_contacted"] == "YES" else 0,
                "copay_tier": int(active_hubs[h]["payer_copay_tier"]),
                "fu_days": fu_days,
                "obs_time": obs_time,
                "reinit_event": ev,
            }

    # 8. LITERAL PATIENT-DAY PILL STOCK-FLOW REPLAY ON ALL 4,200 PATIENTS!
    # Reconstruct exact deterministic permutation mapping from core.simulate_world(core.SEED) to verify 4,200/4,200 exact match!
    sim = core.simulate_world(core.SEED)
    rng_perm = np.random.default_rng(core.SEED + 881)
    all_keys = [(h, p["pt_idx"]) for h in core.HUBS for p in sim["patients"][h]]
    perm = rng_perm.permutation(len(all_keys))
    pid_to_sim = {f"PT26-{rank_i:05d}": all_keys[int(orig_i)] for rank_i, orig_i in enumerate(perm, start=1)}

    patients_by_hub = {h: [] for h in core.HUBS}
    verified_gap_spells = []
    pt_sf_map = {}
    pt_raw_map = {}
    pt_hosp_only_map = {}

    for h in core.HUBS:
        pids_h = sorted([pid for pid, hh in pt_hub.items() if hh == h], key=lambda pid: pid_to_sim[pid][1])
        for pid in pids_h:
            _, pt_idx = pid_to_sim[pid]
            p_sim = sim["patients"][h][pt_idx]
            init_dose = ndc_init_dose[pt_ndc[pid]]
            max_phys, max_raw, max_ho = replay_patient_daily_stockflow(
                pt_fills[pid], pt_ehr_all.get(pid, []), pt_hosp.get(pid, []), init_dose, CUTOFF_DATE,
            )
            sf_cont = 1 if max_phys < 60 else 0
            raw_cont = 1 if max_raw < 60 else 0
            ho_cont = 1 if max_ho < 60 else 0

            # Verify 100.00% exact reconciliation (4,200 / 4,200 patients!) against core.py on sf_cont!
            assert sf_cont == p_sim["sf_cont"], f"Stock-flow mismatch on {pid}: literal={sf_cont} (gap={max_phys}) vs sim={p_sim['sf_cont']} (sf_gap={p_sim['sf_gap']})"

            pt_sf_map[pid] = sf_cont
            pt_raw_map[pid] = raw_cont
            pt_hosp_only_map[pid] = ho_cont

            rec = dict(p_sim)
            rec["patient_id"] = pid
            rec["literal_phys_gap"] = max_phys
            rec["literal_raw_gap"] = max_raw
            rec["sf_cont"] = sf_cont
            rec["raw_claims_cont"] = raw_cont
            rec["hosp_only_cont"] = ho_cont
            patients_by_hub[h].append(rec)

            # Filter outreach register STRICTLY to verified sf_cont == 0 true physical gaps!
            if sf_cont == 0:
                sp = dict(outreach_map[pid])
                sp["patient_id"] = pid
                verified_gap_spells.append(sp)

    # 9. D5: drug_trough_lab_panels_2026.tsv
    lab_panels = []
    s1_trough_check = []
    n_labs_total = 0
    with open(os.path.join(target_dir, "drug_trough_lab_panels_2026.tsv"), newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f, delimiter="\t"):
            n_labs_total += 1
            pid = r["patient_id"]
            h = xwalk[r["branch_code"]]
            pos = 1 if r["therapeutic_status"] == "THERAPEUTIC" else 0
            if r["lab_context"] == "ROUTINE_MONITORING":
                lab_panels.append({
                    "patient_id": pid,
                    "hub": h,
                    "is_auto": auto_map[pid],
                    "sf_cont": pt_sf_map[pid],
                    "streak_k": int(r["fill_streak_num"]),
                    "trough_pos": pos,
                })
            else:
                s1_trough_check.append({
                    "patient_id": pid,
                    "hub": h,
                    "sf_cont": pt_sf_map[pid],
                    "hosp_only_cont": pt_hosp_only_map[pid],
                    "trough_pos": pos,
                })

    data = {
        "patients": patients_by_hub,
        "s1_trough_check": s1_trough_check,
        "gap_spells": verified_gap_spells,
        "lab_panels": lab_panels,
        "active_hubs": active_hubs,
    }
    conformance = {
        "d1_claims": n_claims,
        "d1_legacy_q1": n_legacy_d1,
        "d2_ehr_encounters": n_ehr,
        "d3_inpatient_stays": n_hosp_ward,
        "d3_ed_visits": n_ed_obs,
        "d4a_outreach_alerts": n_outreach_total,
        "d4a_verified_gap_spells": len(verified_gap_spells),
        "d4a_false_claims_alerts": n_outreach_total - len(verified_gap_spells),
        "d4b_autorefill_patients": len(auto_map),
        "d5_total_labs": n_labs_total,
        "d5_routine_labs": len(lab_panels),
        "d5_gap_workup_labs": len(s1_trough_check),
        "d6_active_hubs": len(active_hubs),
        "d6_drafts_excluded": n_drafts,
        "total_patients_4200": sum(len(patients_by_hub[h]) for h in core.HUBS),
    }
    return data, conformance


if __name__ == "__main__":
    d, c = load_conformed()
    print("Conformed ag_task8 Pass 3:", c)
    c1, _, f1 = core.fit_s1_golden(d)
    c2, _, f2 = core.fit_s2_golden(d)
    c3, _, f3 = core.fit_s3_golden(d)
    m, fg = core.assemble(c1, c2, c3)
    print("Golden rates:", {h: round(m[h], 2) for h in core.HUBS})
    print(f"F1={f1:.2f}pp, F2={f2:.2f}pp, F3={f3:.2f}pp, Net={fg['A_network_persistence_pct']:.2f}%")
