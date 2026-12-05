#!/usr/bin/env python3
"""Generate all tabular and workbook input files in ag_task7/target/ (D1..D6 + crosswalk + 2 tabular distractors).

Zero synthetic index columns (real Canadian DD/MM/YYYY & YYYY-MM-DD calendar dates only),
zero *_flag 0/1 columns (domain strings only), 100% 1:1 cross-table reconciliation across D1..D6.
"""
import csv
import datetime as dt
import os
import sys
import numpy as np
import openpyxl
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, ".claude", "skills", "reduce-house-fixes", "scripts", "writers"))

import core  # noqa: E402
import postprocess  # noqa: E402

ORG = "Pacific Cascade Health Authority"

TARGET_DIR = os.path.join(os.path.dirname(HERE), "target")

HOSP_META = {
    "VICT-GEN": ("Victoria General Hospital", "BC-VG1", "HUB-VAN-ISL", "SD-VAN-ISL-S", "Vancouver Island South", 148),
    "NANA-REG": ("Nanaimo Regional Hospital", "BC-NR2", "HUB-VAN-ISL", "SD-VAN-ISL-C", "Vancouver Island Central", 112),
    "KELO-MED": ("Kelowna Medical Centre", "BC-KM3", "HUB-OKAN-THOMP", "SD-OKAN-CENT", "Central Okanagan", 136),
    "KAML-RIV": ("Kamloops Riverside Hospital", "BC-KR4", "HUB-OKAN-THOMP", "SD-THOMP-VAL", "Thompson Valley", 104),
    "PG-NORTH": ("Prince George Northern Hospital", "BC-PG5", "HUB-NORTH-BC", "SD-NORTH-REG", "Northern Interior", 92),
    "VERN-VAL": ("Vernon Valley Hospital", "BC-VV6", "HUB-OKAN-THOMP", "SD-OKAN-NTH", "North Okanagan", 96),
    "COUR-BAY": ("Courtenay Bay Hospital", "BC-CB7", "HUB-VAN-ISL", "SD-VAN-ISL-N", "Vancouver Island North", 84),
}

SERVICE_LINES = ["General Medicine", "Orthopaedics", "Cardiology", "General Surgery", "Respirology", "Neurology"]


def _fmt_date(d: dt.date, canadian_slash: bool) -> str:
    return d.strftime("%d/%m/%Y") if canadian_slash else d.strftime("%Y-%m-%d")


def _style_header(ws, n_cols: int):
    hdr_fill = PatternFill("solid", fgColor="1B365D")
    hdr_font = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    thin = Side(style="thin", color="D0D7DE")
    border = Border(left=thin, right=thin, top=thin, bottom=thin)
    for col in range(1, n_cols + 1):
        c = ws.cell(row=1, column=col)
        c.fill = hdr_fill
        c.font = hdr_font
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        c.border = border
    ws.row_dimensions[1].height = 24


def generate_pack():
    os.makedirs(TARGET_DIR, exist_ok=True)
    data = core.simulate_world(core.SEED)
    rng_fmt = np.random.default_rng(core.SEED + 911)
    base_date = dt.date(2026, 1, 1)

    # Map every hospital's local episode index -> deterministic global episode_id + exact admission/discharge dates
    ep_id_map = {}
    ep_adm_map = {}
    ep_dis_map = {}

    # Pre-index transfers by (hospital, local_episode_idx) so D1 admission/discharge strictly enclose every D3 transfer & ALC stay!
    xfer_by_ep = {}
    for r in data["transfers"]:
        xfer_by_ep[(r["orig_hosp"], r["ep_local_idx"])] = (int(r["day_of_year"]), float(r["alc_days"]))

    # 1. Crosswalk: hospital_code_crosswalk.csv
    xwalk_path = os.path.join(TARGET_DIR, "hospital_code_crosswalk.csv")
    with open(xwalk_path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow([
            "legacy_facility_code", "hospital_id", "hospital_name",
            "diagnostic_hub_id", "primary_stepdown_id", "health_service_area", "cutover_date",
        ])
        for h in core.HOSPITALS:
            name, leg, hub, sd, area, _ = HOSP_META[h]
            w.writerow([leg, h, name, hub, sd, area, "2026-04-01"])

    # 2. D1: inpatient_episode_abstracts_2026.csv (26,000 rows, clinically valid stay bounds enclosing D2 orders & D3 transfers)
    d1_path = os.path.join(TARGET_DIR, "inpatient_episode_abstracts_2026.csv")
    ep_counter = 1
    with open(d1_path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow([
            "episode_id", "facility_code", "admission_date", "discharge_date",
            "service_line", "coded_cmi", "direct_inpatient_cost_cad",
        ])
        for h in core.HOSPITALS:
            _, leg, _, _, _, _ = HOSP_META[h]
            d1h = data["d1_ep"][h]
            n = d1h["n_ep"]
            wks = d1h["wk_arr"]
            cmis = d1h["cmi_arr"]
            dirs = d1h["dir_arr"]
            ep_id_map[h] = []
            ep_adm_map[h] = []
            ep_dis_map[h] = []
            sl_idx = rng_fmt.integers(0, len(SERVICE_LINES), size=n)
            dow = rng_fmt.integers(0, 3, size=n)
            los_base = rng_fmt.integers(4, 9, size=n)
            for i in range(n):
                eid = f"EP26-{ep_counter:06d}"
                ep_counter += 1
                wk_start = base_date + dt.timedelta(days=int(wks[i]) * 7)
                adm_d = wk_start + dt.timedelta(days=int(dow[i]))
                los_d = int(los_base[i])
                xf_info = xfer_by_ep.get((h, i))
                if xf_info is not None:
                    t_doy, alc_d = xf_info
                    t_date = base_date + dt.timedelta(days=t_doy)
                    # Guarantee admission_date <= transfer_request_date AND within [wk_start, wk_start+6]!
                    if adm_d > t_date:
                        adm_d = max(wk_start, t_date - dt.timedelta(days=int(rng_fmt.integers(0, 2))))
                        if adm_d > t_date:
                            adm_d = t_date
                    # Guarantee discharge_date > transfer_request_date + ceil(alc_wait_days) so alc_wait_days < LOS!
                    min_los = (t_date - adm_d).days + int(np.ceil(alc_d)) + 1
                    los_d = max(los_d, min_los)
                dis_d = min(dt.date(2027, 1, 16), adm_d + dt.timedelta(days=los_d))
                in_q1 = adm_d < dt.date(2026, 4, 1)
                fcode = leg if in_q1 else h
                ep_id_map[h].append(eid)
                ep_adm_map[h].append(adm_d)
                ep_dis_map[h].append(dis_d)
                w.writerow([
                    eid, fcode,
                    _fmt_date(adm_d, in_q1),
                    _fmt_date(dis_d, in_q1),
                    SERVICE_LINES[int(sl_idx[i])],
                    f"{cmis[i]:.5f}",
                    f"{dirs[i]:.2f}",
                ])

    # 3. D2: shared_diagnostic_orders_2026.csv (~46,700 rows, 1:1 weekly GL conservation AND adm_d <= ord_d <= dis_d!)
    d2_path = os.path.join(TARGET_DIR, "shared_diagnostic_orders_2026.csv")
    req_counter = 1
    with open(d2_path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow([
            "requisition_id", "episode_id", "ordering_facility_code",
            "order_date", "modality_code", "test_units", "nominal_chargeback_cad",
        ])
        for h in core.HOSPITALS:
            _, leg, _, _, _, _ = HOSP_META[h]
            q_ep = data["d2_orders"][h]["q_ep"]
            wks = data["d1_ep"][h]["wk_arr"]
            n = q_ep.shape[0]
            for i in range(n):
                eid = ep_id_map[h][i]
                wk = int(wks[i])
                wk_start = base_date + dt.timedelta(days=wk * 7)
                wk_end = wk_start + dt.timedelta(days=6)
                adm_d = ep_adm_map[h][i]
                dis_d = ep_dis_map[h][i]
                hi_d = min(wk_end, dis_d)
                span_days = max(0, (hi_d - adm_d).days)
                for m_idx, m_name in enumerate(core.MODALITIES):
                    cnt = int(q_ep[i, m_idx])
                    if cnt <= 0:
                        continue
                    # Pick order_date strictly inside [adm_d, min(wk_end, dis_d)] (exact weekly GL match + clinically valid!)
                    off = int(rng_fmt.integers(0, span_days + 1)) if span_days > 0 else 0
                    ord_d = adm_d + dt.timedelta(days=off)
                    in_q1_o = ord_d < dt.date(2026, 4, 1)
                    w.writerow([
                        f"REQ26-{req_counter:07d}",
                        eid,
                        leg if in_q1_o else h,
                        _fmt_date(ord_d, in_q1_o),
                        m_name,
                        cnt,
                        f"{cnt * core.NOMINAL_FLAT_CHARGEBACK:.2f}",
                    ])
                    req_counter += 1

    # 4. D4: regional_diagnostic_hub_gl_2026.csv (156 rows: 3 hubs x 52 weeks, ZERO modality breakdown!)
    d4_path = os.path.join(TARGET_DIR, "regional_diagnostic_hub_gl_2026.csv")
    with open(d4_path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow([
            "gl_statement_id", "diagnostic_hub_id", "week_start_date", "week_end_date",
            "total_test_units", "nominal_flat_chargeback", "actual_hub_gl_cost", "currency_unit",
        ])
        for idx, r in enumerate(data["hub_weeks"], start=1):
            wk_start = base_date + dt.timedelta(days=(r["week_num"] - 1) * 7)
            wk_end = wk_start + dt.timedelta(days=6)
            in_q1 = wk_start < dt.date(2026, 4, 1)
            if in_q1:
                unit = "CAD_K"
                nom_v = r["nominal_billed_cad"] / 1000.0
                act_v = r["actual_gl_cad"] / 1000.0
                fmt_n, fmt_a = f"{nom_v:.5f}", f"{act_v:.5f}"
            else:
                unit = "CAD"
                fmt_n, fmt_a = f"{r['nominal_billed_cad']:.2f}", f"{r['actual_gl_cad']:.2f}"
            w.writerow([
                f"HUBGL-{idx:04d}",
                r["hub_name"],
                _fmt_date(wk_start, in_q1),
                _fmt_date(wk_end, in_q1),
                r["total_units"],
                fmt_n,
                fmt_a,
                unit,
            ])

    # 5. D3: interhospital_transfer_chains_2026.csv (~3,870 rows; NO recv_occ column - must join D6!)
    d3_path = os.path.join(TARGET_DIR, "interhospital_transfer_chains_2026.csv")
    with open(d3_path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow([
            "transfer_id", "episode_id", "origin_facility_code",
            "receiving_stepdown_id", "transfer_request_date",
            "alc_wait_days", "ambulance_transport_cad",
        ])
        for idx, r in enumerate(data["transfers"], start=1):
            h = r["orig_hosp"]
            _, leg, _, sd, _, _ = HOSP_META[h]
            eid = ep_id_map[h][r["ep_local_idx"]]
            t_date = base_date + dt.timedelta(days=int(r["day_of_year"]))
            in_q1 = t_date < dt.date(2026, 4, 1)
            w.writerow([
                f"XFER26-{idx:05d}",
                eid,
                leg if in_q1 else h,
                sd,
                _fmt_date(t_date, in_q1),
                f"{r['alc_days']:.4f}",
                f"{r['transport_cad']:.2f}",
            ])

    # 6. D5: travelling_auditor_chart_reviews_2026.tsv (1,910 rows, unique episode_id 1:1 to D1!)
    d5_path = os.path.join(TARGET_DIR, "travelling_auditor_chart_reviews_2026.tsv")
    with open(d5_path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, delimiter="\t")
        w.writerow([
            "audit_id", "episode_id", "facility_code", "audit_date",
            "auditor_id", "auditor_role", "coded_cmi", "auditor_reviewed_cmi",
        ])
        for idx, r in enumerate(data["audits"], start=1):
            h = r["hosp"]
            _, leg, _, _, _, _ = HOSP_META[h]
            eid = ep_id_map[h][r["ep_local_idx"]]
            dis_d = ep_dis_map[h][r["ep_local_idx"]]
            aud_d = min(dt.date(2027, 1, 15), dis_d + dt.timedelta(days=int(rng_fmt.integers(5, 24))))
            in_q1 = aud_d < dt.date(2026, 4, 1)
            role = "PROVINCIAL_REFERENCE_PANEL" if r["auditor"] == "PROV-REF-PANEL" else "TRAVELLING_PHYSICIAN_AUDITOR"
            w.writerow([
                f"AUD26-{idx:05d}",
                eid,
                leg if in_q1 else h,
                _fmt_date(aud_d, in_q1),
                r["auditor"],
                role,
                f"{r['coded_cmi']:.5f}",
                f"{r['auditor_cmi']:.5f}",
            ])

    # 7. D6: pcha_2027_hospital_gl_and_capacity.xlsx (2 sheets: Hospital_Budget_2027 + Stepdown_Daily_Occupancy_2026)
    wb = openpyxl.Workbook()
    ws1 = wb.active
    ws1.title = "Hospital_Budget_2027"
    hdr1 = [
        "hospital_id", "hospital_name", "diagnostic_hub_id", "primary_stepdown_id",
        "budget_status", "episodes_2027", "proj_2027_acute_occ", "proj_2027_stepdown_occ",
        "alc_bed_day_rate_cad", "interfacility_transport_cad", "effective_date",
    ]
    ws1.append(hdr1)
    # 7 APPROVED rows
    for h in core.HOSPITALS:
        hp = core.HOSP_PARAMS[h]
        name, _, hub, sd, _, _ = HOSP_META[h]
        ws1.append([
            h, name, hub, sd, "APPROVED",
            hp["episodes_2027"],
            round(hp["own_occ_base"], 3),
            round(hp["recv_occ_2027"], 3),
            core.ALC_BED_DAY_CAD,
            core.TRANSFER_TRANSPORT_CAD,
            "2027-01-01",
        ])
    # 4 superseded DRAFT_REV1 rows spanning a mixed neutral subset across tiers
    drafts = [
        ("VICT-GEN", "Victoria General Hospital", "HUB-VAN-ISL", "SD-VAN-ISL-S", "DRAFT_REV1", 5120, 0.880, 0.850, 610.0, 790.0, "2026-10-15"),
        ("NANA-REG", "Nanaimo Regional Hospital", "HUB-VAN-ISL", "SD-VAN-ISL-C", "DRAFT_REV1", 3740, 0.865, 0.860, 610.0, 790.0, "2026-10-15"),
        ("COUR-BAY", "Courtenay Bay Hospital", "HUB-VAN-ISL", "SD-VAN-ISL-N", "DRAFT_REV1", 2760, 0.835, 0.815, 610.0, 790.0, "2026-10-15"),
        ("PG-NORTH", "Prince George Northern Hospital", "HUB-NORTH-BC", "SD-NORTH-REG", "DRAFT_REV1", 2850, 0.855, 0.905, 610.0, 790.0, "2026-10-15"),
    ]
    for row in drafts:
        ws1.append(list(row))
    _style_header(ws1, len(hdr1))
    for col_i, w_val in enumerate([13, 30, 18, 16, 14, 14, 18, 20, 18, 22, 14], start=1):
        ws1.column_dimensions[openpyxl.utils.get_column_letter(col_i)].width = w_val

    ws2 = wb.create_sheet("Stepdown_Daily_Occupancy_2026")
    hdr2 = ["stepdown_id", "obs_date", "daily_bed_occupancy", "staffed_stepdown_beds"]
    ws2.append(hdr2)
    for h in core.HOSPITALS:
        _, _, _, sd, _, beds = HOSP_META[h]
        occ_arr = data["stepdown_daily_occ"][sd]
        for d_i in range(365):
            cur_d = base_date + dt.timedelta(days=d_i)
            ws2.append([sd, cur_d.strftime("%Y-%m-%d"), round(float(occ_arr[d_i]), 5), beds])
    _style_header(ws2, len(hdr2))
    for col_i, w_val in enumerate([16, 14, 20, 20], start=1):
        ws2.column_dimensions[openpyxl.utils.get_column_letter(col_i)].width = w_val

    d6_path = os.path.join(TARGET_DIR, "pcha_2027_hospital_gl_and_capacity.xlsx")
    wb.save(d6_path)
    postprocess.normalize_ooxml(
        d6_path, "Nicole Rose", "Elizabeth Keller",
        "2027-01-12T17:14:00Z", "2027-01-18T19:42:38Z",
        excel=True, company=ORG,
    )

    # 7b. 10th usable file: auditor_panel_roster_2026.csv (neutral BC physician credential roster, zero graph edge leak!)
    aud_roster_path = os.path.join(TARGET_DIR, "auditor_panel_roster_2026.csv")
    aud_specs = [
        ("PROV-REF-PANEL", "Provincial Reference Consensus Panel", "PROVINCIAL_REFERENCE_PANEL", "Provincial Health Services", "Internal Medicine & Health Info Panel", "BC-PANEL-001", 2021),
        ("AUD-01", "Dr. Gregory Halvorsen", "TRAVELLING_PHYSICIAN_AUDITOR", "Vancouver Coastal", "Internal Medicine", "CPSBC-38412", 2023),
        ("AUD-02", "Dr. Priya Subramanian", "TRAVELLING_PHYSICIAN_AUDITOR", "Fraser Health", "Hospitalist Medicine", "CPSBC-41205", 2024),
        ("AUD-03", "Dr. Kenneth MacLeod", "TRAVELLING_PHYSICIAN_AUDITOR", "Vancouver Coastal", "General Surgery", "CPSBC-29844", 2022),
        ("AUD-04", "Dr. Hannah Lindstrom", "TRAVELLING_PHYSICIAN_AUDITOR", "Provincial Health Services", "Cardiology", "CPSBC-44918", 2024),
        ("AUD-05", "Dr. David Okafor", "TRAVELLING_PHYSICIAN_AUDITOR", "Fraser Health", "Critical Care", "CPSBC-37650", 2023),
        ("AUD-06", "Dr. Claire Beauchamp", "TRAVELLING_PHYSICIAN_AUDITOR", "Vancouver Coastal", "Orthopaedics", "CPSBC-33109", 2022),
        ("AUD-07", "Dr. Raymond Chiu", "TRAVELLING_PHYSICIAN_AUDITOR", "Provincial Health Services", "Respirology", "CPSBC-40527", 2024),
        ("AUD-08", "Dr. Megan Gallagher", "TRAVELLING_PHYSICIAN_AUDITOR", "Fraser Health", "Internal Medicine", "CPSBC-35891", 2023),
        ("AUD-09", "Dr. Tariq Al-Mansoor", "TRAVELLING_PHYSICIAN_AUDITOR", "Vancouver Coastal", "Hospitalist Medicine", "CPSBC-42716", 2025),
        ("AUD-10", "Dr. Heather Kowalski", "TRAVELLING_PHYSICIAN_AUDITOR", "Provincial Health Services", "Neurology", "CPSBC-31942", 2022),
        ("AUD-11", "Dr. Samuel Tremblay", "TRAVELLING_PHYSICIAN_AUDITOR", "Fraser Health", "General Medicine", "CPSBC-39104", 2023),
        ("AUD-12", "Dr. Catherine O'Donnell", "TRAVELLING_PHYSICIAN_AUDITOR", "Vancouver Coastal", "Cardiology", "CPSBC-43860", 2025),
    ]
    with open(aud_roster_path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["auditor_id", "reviewer_name", "panel_role", "home_authority", "specialty", "cpsbc_license_ref", "panel_effective_year"])
        for row in aud_specs:
            w.writerow(list(row))

    # 8. Distractor 1: hospital_parking_passes_2026.csv (hospital-proportional smooth monthly series + slight pricing mix noise)
    dist1_path = os.path.join(TARGET_DIR, "hospital_parking_passes_2026.csv")
    with open(dist1_path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["month_2026", "hospital_id", "staff_passes_issued", "visitor_tickets", "parking_gross_cad"])
        for mo in range(1, 13):
            seas = 1.0 + 0.06 * np.sin(2.0 * np.pi * (mo - 4) / 12.0)
            for h in core.HOSPITALS:
                ep_scale = core.HOSP_PARAMS[h]["episodes_2027"] / 5200.0
                sp = int(round(1080 * ep_scale * float(rng_fmt.uniform(0.95, 1.05))))
                vt = int(round(9400 * ep_scale * seas * float(rng_fmt.uniform(0.93, 1.07))))
                staff_rate = float(rng_fmt.uniform(66.0, 71.0))
                vis_rate = float(rng_fmt.uniform(4.95, 5.65))
                rev = sp * staff_rate + vt * vis_rate
                w.writerow([f"2026-{mo:02d}", h, sp, vt, f"{rev:.2f}"])

    # 9. Distractor 2: cafeteria_food_service_2026.xlsx (hospital-proportional quarterly meals + realistic unit cost variation)
    wb_d = openpyxl.Workbook()
    wsd = wb_d.active
    wsd.title = "Cafeteria_Summary_2026"
    wsd.append(["quarter", "hospital_id", "patient_trays_served", "retail_transactions", "food_supplies_cad"])
    for q_idx, q in enumerate(("2026-Q1", "2026-Q2", "2026-Q3", "2026-Q4")):
        q_seas = [1.04, 0.98, 0.96, 1.03][q_idx]
        for h in core.HOSPITALS:
            ep_scale = core.HOSP_PARAMS[h]["episodes_2027"] / 5200.0
            tr = int(round(34000 * ep_scale * q_seas * float(rng_fmt.uniform(0.95, 1.05))))
            rt = int(round(56000 * ep_scale * q_seas * float(rng_fmt.uniform(0.94, 1.06))))
            cost = tr * float(rng_fmt.uniform(7.15, 7.65)) + rt * float(rng_fmt.uniform(4.65, 5.10))
            wsd.append([q, h, tr, rt, round(cost, 2)])
    _style_header(wsd, 5)
    for col_i, w_val in enumerate([12, 14, 20, 20, 18], start=1):
        wsd.column_dimensions[openpyxl.utils.get_column_letter(col_i)].width = w_val
    dist2_path = os.path.join(TARGET_DIR, "cafeteria_food_service_2026.xlsx")
    wb_d.save(dist2_path)
    postprocess.normalize_ooxml(
        dist2_path, "Colton Price", "Robert Benton",
        "2027-01-08T18:22:00Z", "2027-01-13T21:05:14Z",
        excel=True, company=ORG,
    )

    print(f"Generated ag_task7 tabular/workbook files: {ep_counter - 1} episodes, {req_counter - 1} diagnostic requisitions, {len(data['transfers'])} transfers, {len(data['audits'])} audits.")


if __name__ == "__main__":
    generate_pack()
