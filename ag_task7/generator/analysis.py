#!/usr/bin/env python3
"""Read ag_task7/target/ from scratch, clean all Layer 1 quirks, and reconstruct exact core-format data dict."""
import csv
import datetime as dt
import os
import sys
import numpy as np
import openpyxl

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import core  # noqa: E402

TARGET_DIR = os.path.join(os.path.dirname(HERE), "target")


def parse_date(s: str) -> dt.date:
    s = s.strip()
    if "/" in s:
        return dt.datetime.strptime(s, "%d/%m/%Y").date()
    return dt.datetime.strptime(s, "%Y-%m-%d").date()


def load_conformed(target_dir=TARGET_DIR):
    """Parse all 6 production datasets + crosswalk directly from disk (zero synthetic helper columns)."""
    # 1. Crosswalk
    xwalk = {}
    hosp_to_hub = {}
    with open(os.path.join(target_dir, "hospital_code_crosswalk.csv"), newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            xwalk[row["legacy_facility_code"]] = row["hospital_id"]
            xwalk[row["hospital_id"]] = row["hospital_id"]
            hosp_to_hub[row["hospital_id"]] = row["diagnostic_hub_id"]

    # 2. D6: pcha_2027_hospital_gl_and_capacity.xlsx
    wb = openpyxl.load_workbook(os.path.join(target_dir, "pcha_2027_hospital_gl_and_capacity.xlsx"), data_only=True)
    ws_bud = wb["Hospital_Budget_2027"]
    hdr_b = [c.value for c in next(ws_bud.iter_rows(min_row=1, max_row=1))]
    approved_budget = {}
    draft_excluded = 0
    for row in ws_bud.iter_rows(min_row=2, values_only=True):
        if row[0] is None:
            continue
        rec = dict(zip(hdr_b, row))
        if rec["budget_status"] != "APPROVED":
            draft_excluded += 1
            continue
        approved_budget[rec["hospital_id"]] = rec

    ws_occ = wb["Stepdown_Daily_Occupancy_2026"]
    hdr_o = [c.value for c in next(ws_occ.iter_rows(min_row=1, max_row=1))]
    occ_lookup = {}
    occ_rows = 0
    for row in ws_occ.iter_rows(min_row=2, values_only=True):
        if row[0] is None:
            continue
        rec = dict(zip(hdr_o, row))
        occ_lookup[(rec["stepdown_id"], parse_date(str(rec["obs_date"])))] = float(rec["daily_bed_occupancy"])
        occ_rows += 1

    # 3. D1: inpatient_episode_abstracts_2026.csv
    ep_cmi_by_h = {h: [] for h in core.HOSPITALS}
    ep_dir_by_h = {h: [] for h in core.HOSPITALS}
    ep_coded_cmi = {}
    ep_hosp = {}
    d1_legacy = 0
    d1_rows = 0
    with open(os.path.join(target_dir, "inpatient_episode_abstracts_2026.csv"), newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            d1_rows += 1
            raw_code = row["facility_code"]
            if raw_code != xwalk[raw_code]:
                d1_legacy += 1
            h = xwalk[raw_code]
            cmi = float(row["coded_cmi"])
            dc = float(row["direct_inpatient_cost_cad"])
            ep_cmi_by_h[h].append(cmi)
            ep_dir_by_h[h].append(dc)
            ep_coded_cmi[row["episode_id"]] = cmi
            ep_hosp[row["episode_id"]] = h

    d1_ep = {}
    for h in core.HOSPITALS:
        cmi_a = np.array(ep_cmi_by_h[h], dtype=float)
        dir_a = np.array(ep_dir_by_h[h], dtype=float)
        d1_ep[h] = {
            "n_ep": len(cmi_a),
            "cmi_mean": float(np.mean(cmi_a)),
            "direct_mean": float(np.mean(dir_a)),
            "direct_per_raw_cmi": float(np.sum(dir_a) / np.sum(cmi_a)),
        }

    # 4. D4: regional_diagnostic_hub_gl_2026.csv (load weekly intervals & convert Q1 CAD_K -> CAD)
    d4_rows = []
    d4_cadk = 0
    hub_week_intervals = {}
    with open(os.path.join(target_dir, "regional_diagnostic_hub_gl_2026.csv"), newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            ws = parse_date(row["week_start_date"])
            we = parse_date(row["week_end_date"])
            mult = 1000.0 if row["currency_unit"] == "CAD_K" else 1.0
            if row["currency_unit"] == "CAD_K":
                d4_cadk += 1
            rec = {
                "hub_name": row["diagnostic_hub_id"],
                "hub_id": core.HUB_NAMES.index(row["diagnostic_hub_id"]),
                "week_start": ws,
                "week_end": we,
                "total_units": int(row["total_test_units"]),
                "nominal_billed_cad": float(row["nominal_flat_chargeback"]) * mult,
                "actual_gl_cad": float(row["actual_hub_gl_cost"]) * mult,
                "q_mod": np.zeros(4, dtype=float),
            }
            d4_rows.append(rec)
            hub_week_intervals.setdefault(rec["hub_name"], []).append(rec)

    # Sort intervals for exact date-range lookup
    for hn in hub_week_intervals:
        hub_week_intervals[hn].sort(key=lambda r: r["week_start"])

    # 5. D2: shared_diagnostic_orders_2026.csv -> join to D1/crosswalk & roll up 1:1 into D4 hub-weeks!
    d2_tot_by_h = {h: np.zeros(4, dtype=float) for h in core.HOSPITALS}
    d2_rows = 0
    d2_legacy = 0
    mod_idx = {m: i for i, m in enumerate(core.MODALITIES)}
    base_d = dt.date(2026, 1, 1)
    with open(os.path.join(target_dir, "shared_diagnostic_orders_2026.csv"), newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            d2_rows += 1
            raw_code = row["ordering_facility_code"]
            if raw_code != xwalk[raw_code]:
                d2_legacy += 1
            h = xwalk[raw_code]
            hn = hosp_to_hub[h]
            ord_d = parse_date(row["order_date"])
            wk_i = (ord_d - base_d).days // 7
            mi = mod_idx[row["modality_code"]]
            units = int(row["test_units"])
            d2_tot_by_h[h][mi] += units
            target_wk = hub_week_intervals[hn][wk_i]
            assert target_wk["week_start"] <= ord_d <= target_wk["week_end"], "D2 order date outside D4 week!"
            target_wk["q_mod"][mi] += units

    # Verify exact 1:1 D2->D4 conservation!
    for r in d4_rows:
        assert int(round(float(np.sum(r["q_mod"])))) == r["total_units"], "D2 vs D4 unit mismatch!"

    d2_orders = {}
    for h in core.HOSPITALS:
        n_ep = d1_ep[h]["n_ep"]
        d2_orders[h] = {
            "n_ep": n_ep,
            "q_tot": d2_tot_by_h[h],
            "orders_per_ep_obs": d2_tot_by_h[h] / float(n_ep),
            "total_orders": int(round(float(np.sum(d2_tot_by_h[h])))),
        }

    # 6. D3: interhospital_transfer_chains_2026.csv -> join to D6 Stepdown_Daily_Occupancy_2026!
    transfers = []
    d3_legacy = 0
    with open(os.path.join(target_dir, "interhospital_transfer_chains_2026.csv"), newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            raw_code = row["origin_facility_code"]
            if raw_code != xwalk[raw_code]:
                d3_legacy += 1
            h = xwalk[raw_code]
            sd = row["receiving_stepdown_id"]
            td = parse_date(row["transfer_request_date"])
            recv_occ = occ_lookup[(sd, td)]
            transfers.append({
                "orig_hosp": h,
                "stepdown_id": sd,
                "recv_occ": recv_occ,
                "alc_days": float(row["alc_wait_days"]),
                "transport_cad": float(row["ambulance_transport_cad"]),
            })

    # 7. D5: travelling_auditor_chart_reviews_2026.tsv -> join by episode_id to D1!
    audits = []
    d5_legacy = 0
    with open(os.path.join(target_dir, "travelling_auditor_chart_reviews_2026.tsv"), newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f, delimiter="\t"):
            raw_code = row["facility_code"]
            if raw_code != xwalk[raw_code]:
                d5_legacy += 1
            h = xwalk[raw_code]
            eid = row["episode_id"]
            coded = float(row["coded_cmi"])
            assert abs(coded - ep_coded_cmi[eid]) < 1e-4, "D5 coded_cmi vs D1 mismatch!"
            assert ep_hosp[eid] == h, "D5 hospital vs D1 mismatch!"
            aud_c = float(row["auditor_reviewed_cmi"])
            audits.append({
                "hosp": h,
                "auditor": row["auditor_id"],
                "coded_cmi": coded,
                "auditor_cmi": aud_c,
                "gap": coded - aud_c,
                "is_ref_panel": 1 if row["auditor_id"] == "PROV-REF-PANEL" else 0,
            })

    data = {
        "hub_weeks": d4_rows,
        "d2_orders": d2_orders,
        "transfers": transfers,
        "audits": audits,
        "d1_ep": d1_ep,
        "approved_budget": approved_budget,
    }
    conformance = {
        "d1_rows": d1_rows,
        "d1_legacy_q1": d1_legacy,
        "d2_requisitions": d2_rows,
        "d2_total_units": sum(d2_orders[h]["total_orders"] for h in core.HOSPITALS),
        "d2_legacy_q1": d2_legacy,
        "d3_transfers": len(transfers),
        "d3_legacy_q1": d3_legacy,
        "d4_hub_weeks": len(d4_rows),
        "d4_cadk_rows": d4_cadk,
        "d5_audits": len(audits),
        "d5_legacy_q1": d5_legacy,
        "d6_approved_hospitals": len(approved_budget),
        "d6_drafts_excluded": draft_excluded,
        "d6_daily_occ_rows": occ_rows,
        "total_episodes_2027": sum(int(approved_budget[h]["episodes_2027"]) for h in core.HOSPITALS),
    }
    return data, conformance


if __name__ == "__main__":
    d, c = load_conformed()
    print("Conformance:", c)
    c1, p1, f1 = core.fit_s1_golden(d)
    c2, p2, f2 = core.fit_s2_golden(d)
    c3, p3, f3 = core.fit_s3_golden(d)
    m, figs = core.assemble(d, c1, c2, c3)
    print("Conformed golden:", {h: round(m[h], 1) for h in core.HOSPITALS})
    print("Falsification:", round(f1, 2), round(f2, 3), round(f3, 2))
