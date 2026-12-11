#!/usr/bin/env python3
"""Generate Trondelag Regional Enterprise Board (ag_task6 v2) input pack files in target/.

Reads exact structural simulations from core.py (SEED = 6021 with decoupled per-step RNGs)
and emits 12 data/spreadsheet files (docs.py writes 3 LibreOffice Writer PDFs for 15 total
files: 12 usable + 3 unlabelled distractors). All Excel workbooks are normalized via
postprocess.normalize_ooxml with distinct Europe/Oslo timestamps <= 2026-12-31.
"""
import csv
import datetime as dt
import os
import sys

import numpy as np
import openpyxl
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
REPO = os.path.dirname(TASK_DIR)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(REPO, ".claude", "skills", "reduce-house-fixes", "scripts", "writers"))

import core  # noqa: E402
import postprocess  # noqa: E402

ORG = "Trondelag Regional Enterprise Board"
NAVY = "1A365D"
ZEBRA = "F7FAFC"
BORDER_CLR = "CBD5E1"
THIN = Side(style="thin", color=BORDER_CLR)
BOX = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)

LEGACY_COUNTY = {
    "TROND-MAR": "Sor-Trondelag Coastal District",
    "ORDA-MET": "Orkland Industrial District",
    "STEI-AGR": "Innherred North District",
    "VERD-FAB": "Verdal Maritime Yard District",
    "STJO-LOG": "Vaernes Transport Corridor",
    "NAMS-FOR": "Namdalen Valley District",
}

MUNICIPALITIES = {
    "TROND-MAR": ["Trondheim", "Malvik", "Melhus", "Skaun"],
    "ORDA-MET": ["Orkland", "Heim", "Hitra", "Rindal"],
    "STEI-AGR": ["Steinkjer", "Inderoy", "Snasa", "Verdal North"],
    "VERD-FAB": ["Verdal", "Levanger", "Frosta", "Inderoy South"],
    "STJO-LOG": ["Stjordal", "Meraker", "Selbu", "Malvik East"],
    "NAMS-FOR": ["Namsos", "Overhalla", "Grong", "Hoylandet"],
}

EXTERNAL_MUNICIPALITIES = ["Oppdal", "Roros", "Froya", "Holtalen", "Tydal", "Osen"]

CLUSTER_NACE = {
    "TROND-MAR": (["C30_MARITIME", "C28_MACHINERY", "C25_FABRICATION"], [0.62, 0.24, 0.14]),
    "ORDA-MET": (["C24_METALS", "C25_FABRICATION", "C28_MACHINERY"], [0.64, 0.22, 0.14]),
    "STEI-AGR": (["C10_FOOD_BIO", "C16_TIMBER", "C28_MACHINERY"], [0.66, 0.20, 0.14]),
    "VERD-FAB": (["C25_FABRICATION", "C30_MARITIME", "C24_METALS"], [0.58, 0.28, 0.14]),
    "STJO-LOG": (["H52_LOGISTICS", "H49_FREIGHT", "C10_FOOD_BIO"], [0.60, 0.28, 0.12]),
    "NAMS-FOR": (["C16_TIMBER", "C10_FOOD_BIO", "H49_FREIGHT"], [0.68, 0.18, 0.14]),
}

Q_CODES = [
    "2024-Q1", "2024-Q2", "2024-Q3", "2024-Q4",
    "2025-Q1", "2025-Q2", "2025-Q3", "2025-Q4",
    "2026-Q1", "2026-Q2",
]
Q_DATES = [
    dt.date(2024, 3, 29), dt.date(2024, 6, 28), dt.date(2024, 9, 30), dt.date(2024, 12, 31),
    dt.date(2025, 3, 31), dt.date(2025, 6, 30), dt.date(2025, 9, 30), dt.date(2025, 12, 31),
    dt.date(2026, 3, 31), dt.date(2026, 6, 30),
]

ANNUAL_TRADE_FAIRS = [
    (1, "Nordic Maritime Export Forum Oslo"),
    (1, "Grune Woche Berlin"),
    (2, "Nordic Wood & Forestry Congress Stockholm"),
    (3, "Seafood Expo North Europe Brussels"),
    (3, "LogiMAT Stuttgart"),
    (4, "Hannover Messe"),
    (5, "Nordic Process Metallurgy Summit Gothenburg"),
    (5, "Nor-Shipping Oslo"),
    (6, "Posidonia Maritime Athens"),
    (6, "Nordic Cold-Chain Logistics Copenhagen"),
    (8, "Aqua Nor Trondheim"),
    (8, "ONS Stavanger"),
    (9, "SMM Hamburg"),
    (9, "Trondelag Agri-Bio Showcase Steinkjer"),
    (10, "SIAL Paris"),
    (10, "EuroBLECH Fabrication Hanover"),
    (11, "Metstrade Amsterdam"),
    (11, "Nordic Rail & Freight Expo Lillestrom"),
]

TOWER_ZONES = [
    ("Fosen Peninsula", 26),
    ("Orkland Ridge", 21),
    ("Innherred Basin", 31),
    ("Namdalen North", 18),
    ("Roros Plateau", 24),
    ("Oppdal Valley", 19),
    ("Hitra Froya Coast", 28),
    ("Gauldalen Corridor", 22),
]


def _month_end(m_idx):
    yr = 2023 + (m_idx // 12)
    mo = 1 + (m_idx % 12)
    ny, nm = (yr + 1, 1) if mo == 12 else (yr, mo + 1)
    return dt.date(ny, nm, 1) - dt.timedelta(days=1)


def _fmt_date(d, slash=False):
    return d.strftime("%d/%m/%Y") if slash else d.strftime("%Y-%m-%d")


def _style_sheet(ws, headers, rows, num_fmts=None, widths=None):
    fill_h = PatternFill("solid", fgColor=NAVY)
    for ci, h in enumerate(headers, start=1):
        c = ws.cell(row=1, column=ci, value=h)
        c.fill = fill_h
        c.font = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        c.border = BOX
    ws.row_dimensions[1].height = 24
    for ri, row in enumerate(rows, start=2):
        bg = PatternFill("solid", fgColor=ZEBRA if ri % 2 == 1 else "FFFFFF")
        for ci, val in enumerate(row, start=1):
            c = ws.cell(row=ri, column=ci, value=val)
            c.fill = bg
            c.font = Font(name="Calibri", size=10, color="111827")
            c.border = BOX
            if num_fmts and ci - 1 < len(num_fmts) and num_fmts[ci - 1]:
                c.number_format = num_fmts[ci - 1]
            c.alignment = Alignment(horizontal="right" if isinstance(val, (int, float)) else "left", vertical="center")
        ws.row_dimensions[ri].height = 19
    if widths:
        for ci, w in enumerate(widths, start=1):
            ws.column_dimensions[get_column_letter(ci)].width = w
    ws.freeze_panes = "A2"


def _save_xlsx(wb, path, creator, created, modified, last_by=None):
    wb.save(path)
    postprocess.normalize_ooxml(
        path,
        creator=creator,
        last_by=last_by or creator,
        created=created,
        modified=modified,
        excel=True,
        company=ORG,
    )


def generate_pack(out_dir):
    os.makedirs(out_dir, exist_ok=True)
    d1 = core.generate_step1(np.random.default_rng(core.SEED + 101))
    d2 = core.generate_step2(np.random.default_rng(core.SEED + 202))
    d3 = core.generate_step3(np.random.default_rng(core.SEED + 303))

    rng_mess = np.random.default_rng(core.SEED + 606)

    # 1. cluster_code_crosswalk.csv
    with open(os.path.join(out_dir, "cluster_code_crosswalk.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["legacy_cluster_code", "canonical_cluster_code", "cluster_name", "legacy_district_name", "cutover_date"])
        for c in core.CLUSTERS:
            sp = core.CLUSTER_SPECS[c]
            w.writerow([sp["legacy"], c, sp["name"], LEGACY_COUNTY[c], "2025-01-01"])

    # 2. cluster_renewal_proposals_2027.xlsx (6 PROPOSED_2027 + 2 DRAFT_2026)
    wb_prop = openpyxl.Workbook()
    ws_p = wb_prop.active
    ws_p.title = "Cluster_Renewal_Proposals"
    prop_rows = []
    for idx, c in enumerate(core.CLUSTERS, start=1):
        sp = core.CLUSTER_SPECS[c]
        prop_rows.append([
            f"TRB-2027-0{idx}", c, sp["name"], "PROPOSED_2027",
            float(core.LINE_RENEW), float(core.LINE_TRANS),
            int(sp["s1_firms_2027"]), int(sp["s2_firms_2027"]), int(sp["s3_estab_2027"]),
            float(sp["s3_local_share"]), "2026-12-11",
        ])
    prop_rows.append(["TRB-2026-D01", "VERD-FAB", core.CLUSTER_SPECS["VERD-FAB"]["name"], "DRAFT_2026", 40.0, 24.0, 114, 98, 92, 0.42, "2026-07-18"])
    prop_rows.append(["TRB-2026-D02", "NAMS-FOR", core.CLUSTER_SPECS["NAMS-FOR"]["name"], "DRAFT_2026", 40.0, 24.0, 102, 88, 86, 0.84, "2026-07-18"])
    _style_sheet(
        ws_p,
        ["proposal_id", "cluster_code", "cluster_name", "status",
         "full_renewal_threshold_nok_m", "transition_threshold_nok_m",
         "planned_2027_grant_firms", "planned_2027_stab_firms", "planned_2027_voucher_estabs",
         "cluster_local_market_share", "prepared_date"],
        prop_rows,
        num_fmts=[None, None, None, None, "0.00", "0.00", "#,##0", "#,##0", "#,##0", "0.00", None],
        widths=[15, 13, 42, 15, 24, 24, 22, 22, 24, 22, 14],
    )
    _save_xlsx(
        wb_prop, os.path.join(out_dir, "cluster_renewal_proposals_2027.xlsx"),
        creator="Anita Edvardsen",
        created="2026-12-11T09:15:00Z",
        modified="2026-12-14T13:42:00Z",
    )

    # 3. sme_modernization_grant_panel_2023_2026.csv (24,000 unique + 150 exact duplicate replays)
    org_nums1 = 910000000 + rng_mess.choice(80000000, size=6000, replace=False)
    firm_ids1 = [f"NO-{int(o):09d}" for o in org_nums1]
    s1_rows = []
    n_obs1 = len(d1["fid"])
    for idx in range(n_obs1):
        fi = int(d1["fid"][idx])
        yr = int(d1["year"][idx])
        c = core.CLUSTERS[int(d1["cluster"][idx])]
        c_out = core.CLUSTER_SPECS[c]["legacy"] if yr < 2025 else c
        d_end = dt.date(yr, 12, 31)
        slash = bool(rng_mess.random() < 0.27)
        s1_rows.append([
            f"GRT-{idx + 1:06d}",
            firm_ids1[fi],
            yr,
            _fmt_date(d_end, slash),
            c_out,
            core.S1_TIERS[int(d1["tier"][idx])],
            f"{d1['age'][idx]:.1f}",
            f"{d1['emp'][idx]:.1f}",
            "AWARDED" if d1["D"][idx] > 0.5 else "NOT_AWARDED",
            f"{d1['y'][idx]:.2f}",
        ])
    dup1 = rng_mess.choice(n_obs1, size=150, replace=False)
    for di in dup1:
        s1_rows.append(list(s1_rows[int(di)]))
    perm1 = rng_mess.permutation(len(s1_rows))
    with open(os.path.join(out_dir, "sme_modernization_grant_panel_2023_2026.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow([
            "grant_obs_id", "org_number", "fiscal_year", "filing_date", "cluster_code",
            "firm_size_tier", "firm_age_years", "employees_fte", "grant_award_status", "annual_value_added_knok",
        ])
        for pi_i in perm1:
            w.writerow(s1_rows[int(pi_i)])

    # 4. cluster_firm_register_2027.xlsx (6 PROPOSED_2027 cluster 2027 firm-size tier counts + 2 DRAFT_2026)
    wb_f1 = openpyxl.Workbook()
    ws_f1 = wb_f1.active
    ws_f1.title = "Eligible_Grant_Mix_2027"
    f1_rows = []
    for idx, c in enumerate(core.CLUSTERS, start=1):
        sp = core.CLUSTER_SPECS[c]
        nf = sp["s1_firms_2027"]
        m0, m1, m2 = sp["s1_mix_2027"]
        n0, n1 = int(round(nf * m0)), int(round(nf * m1))
        n2 = nf - n0 - n1
        f1_rows.append([f"MIX-2027-0{idx}", c, sp["name"], "PROPOSED_2027", n0, n1, n2, nf])
    f1_rows.append(["MIX-2026-D01", "VERD-FAB", core.CLUSTER_SPECS["VERD-FAB"]["name"], "DRAFT_2026", 38, 40, 36, 114])
    f1_rows.append(["MIX-2026-D02", "STEI-AGR", core.CLUSTER_SPECS["STEI-AGR"]["name"], "DRAFT_2026", 44, 34, 24, 102])
    _style_sheet(
        ws_f1,
        ["schedule_id", "cluster_code", "cluster_name", "status",
         "micro_local_firms_2027", "mid_domestic_firms_2027", "large_exporter_firms_2027", "total_eligible_firms_2027"],
        f1_rows,
        num_fmts=[None, None, None, None, "#,##0", "#,##0", "#,##0", "#,##0"],
        widths=[15, 13, 42, 15, 22, 22, 24, 22],
    )
    _save_xlsx(
        wb_f1, os.path.join(out_dir, "cluster_firm_register_2027.xlsx"),
        creator="Synnove Hauge",
        created="2026-12-10T08:40:00Z",
        modified="2026-12-12T14:25:00Z",
    )

    # 5. stabilization_credit_quarterly_panel_2024_2026.csv (10,000 firms x 10 quarters = 100,000 + 180 dups)
    org_nums2 = 810000000 + rng_mess.choice(80000000, size=d2["n_firms"], replace=False)
    firm_ids2 = [f"NO-{int(o):09d}" for o in org_nums2]
    s2_rows = []
    obs_id2 = 1
    for i in range(d2["n_firms"]):
        c = core.CLUSTERS[int(d2["cluster"][i])]
        cap_v = float(d2["cap"][i])
        enr = "ENROLLED" if d2["D"][i] > 0.5 else "INELIGIBLE"
        sc_v = float(d2["score"][i])
        for t in range(d2["n_q"]):
            qd = Q_DATES[t]
            c_out = core.CLUSTER_SPECS[c]["legacy"] if qd.year < 2025 else c
            slash = bool(rng_mess.random() < 0.25)
            s2_rows.append([
                f"STB-{obs_id2:06d}",
                firm_ids2[i],
                Q_CODES[t],
                _fmt_date(qd, slash),
                t,
                c_out,
                f"{cap_v:.4f}",
                f"{sc_v:.5f}",
                enr if t >= 5 else "PRE_WINDOW",
                f"{d2['y'][i, t]:.2f}",
            ])
            obs_id2 += 1
    dup2 = rng_mess.choice(len(s2_rows), size=180, replace=False)
    for di in dup2:
        s2_rows.append(list(s2_rows[int(di)]))
    perm2 = rng_mess.permutation(len(s2_rows))
    with open(os.path.join(out_dir, "stabilization_credit_quarterly_panel_2024_2026.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow([
            "panel_obs_id", "org_number", "quarter_code", "quarter_end_date", "quarter_index",
            "cluster_code", "capital_intensity_index", "baseline_dip_score", "credit_program_status",
            "quarterly_value_added_knok",
        ])
        for pi_i in perm2:
            w.writerow(s2_rows[int(pi_i)])

    # 6. stabilization_eligibility_2027.xlsx (cluster-matched NACE sectors, shuffled)
    wb_s2 = openpyxl.Workbook()
    ws_s2 = wb_s2.active
    ws_s2.title = "Eligible_Firms_2027"
    s2_raw_sched = []
    for c in core.CLUSTERS:
        muns = MUNICIPALITIES[c]
        nace_opts, nace_p = CLUSTER_NACE[c]
        for cap_val in d2["sched_2027"][c]:
            mun = str(rng_mess.choice(muns))
            nace = str(rng_mess.choice(nace_opts, p=nace_p))
            s2_raw_sched.append((c, mun, nace, round(float(cap_val), 4)))
    perm_s2 = rng_mess.permutation(len(s2_raw_sched))
    s2_sched_rows = []
    for s2_id, idx_s in enumerate(perm_s2, start=1):
        c, mun, nace, cap_v = s2_raw_sched[int(idx_s)]
        s2_sched_rows.append([f"ELG-2027-{s2_id:04d}", c, mun, nace, cap_v])
    _style_sheet(
        ws_s2,
        ["applicant_id", "cluster_code", "municipality", "nace_division", "capital_intensity_index"],
        s2_sched_rows,
        num_fmts=[None, None, None, None, "0.0000"],
        widths=[16, 13, 18, 18, 22],
    )
    _save_xlsx(
        wb_s2, os.path.join(out_dir, "stabilization_eligibility_2027.xlsx"),
        creator="Eli Strand",
        created="2026-12-15T09:05:00Z",
        modified="2026-12-16T15:18:00Z",
    )

    # 7. catchment_market_structure_2026.csv + 8. voucher_rollout_schedule_2025_2026.csv + 9. export_voucher_establishment_sales_2023_2026.csv
    estab_codes = []
    for e in d3["estabs"]:
        if e["role"] == "DISTANT_CONTROL":
            estab_codes.append(f"EST-EXT-{e['eid'] + 1:03d}")
        else:
            c = core.CLUSTERS[e["cluster"]]
            tag = "REC" if e["role"] == "RECIPIENT" else "LOC"
            estab_codes.append(f"EST-{c[:3]}-{tag}-{e['eid'] + 1:03d}")

    cat_rows = []
    for e in d3["estabs"]:
        if e["role"] == "DISTANT_CONTROL":
            c_code = "EXTERNAL_CONTROL"
            mun = str(rng_mess.choice(EXTERNAL_MUNICIPALITIES))
        else:
            c_code = core.CLUSTERS[e["cluster"]]
            mun = str(rng_mess.choice(MUNICIPALITIES[c_code]))
        paired = estab_codes[e["paired"]] if e["paired"] >= 0 else ""
        cat_rows.append([estab_codes[e["eid"]], c_code, mun, e["role"], paired, f"{e['local_share']:.4f}"])
    perm_cat = rng_mess.permutation(len(cat_rows))
    with open(os.path.join(out_dir, "catchment_market_structure_2026.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["establishment_id", "cluster_code", "municipality", "catchment_role", "paired_establishment_id", "local_market_share"])
        for pi_i in perm_cat:
            w.writerow(cat_rows[int(pi_i)])

    roll_rows = []
    for e in d3["estabs"]:
        if e["role"] == "RECIPIENT":
            c = core.CLUSTERS[e["cluster"]]
            ad = _month_end(e["act_m"])
            roll_rows.append((e["act_m"], ad, estab_codes[e["eid"]], c))
    roll_rows.sort(key=lambda r: (r[0], r[2]))
    with open(os.path.join(out_dir, "voucher_rollout_schedule_2025_2026.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["voucher_id", "establishment_id", "cluster_code", "activation_month_index", "activation_date"])
        for vid, (am, ad, ecode, c) in enumerate(roll_rows, start=1):
            slash = bool(rng_mess.random() < 0.28)
            w.writerow([f"VCH-{ad.year}-{vid:03d}", ecode, c, am, _fmt_date(ad, slash)])

    s3_rows = []
    n_obs3 = len(d3["eid"])
    for idx in range(n_obs3):
        ei = int(d3["eid"][idx])
        mo = int(d3["month"][idx])
        yr = int(d3["year"][idx])
        role = d3["estabs"][ei]["role"]
        if role == "DISTANT_CONTROL":
            c_out = "EXTERNAL_CONTROL"
        else:
            c = core.CLUSTERS[int(d3["cluster"][idx])]
            c_out = core.CLUSTER_SPECS[c]["legacy"] if yr < 2025 else c
        md = _month_end(mo)
        slash = bool(rng_mess.random() < 0.26)
        s3_rows.append([
            f"SLS-{idx + 1:06d}",
            estab_codes[ei],
            mo,
            _fmt_date(md, slash),
            yr,
            c_out,
            f"{d3['sales'][idx]:.2f}",
        ])
    dup3 = rng_mess.choice(n_obs3, size=110, replace=False)
    for di in dup3:
        s3_rows.append(list(s3_rows[int(di)]))
    perm3 = rng_mess.permutation(len(s3_rows))
    with open(os.path.join(out_dir, "export_voucher_establishment_sales_2023_2026.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["sales_obs_id", "establishment_id", "month_index", "month_end_date", "calendar_year", "cluster_code", "monthly_vat_value_added_knok"])
        for pi_i in perm3:
            w.writerow(s3_rows[int(pi_i)])

    # 10. historical_cluster_program_summary_2024_2026.xlsx (authentic neutral descriptive KPI names, alphabetical)
    wb_h = openpyxl.Workbook()
    ws_h = wb_h.active
    ws_h.title = "Program_Monitoring_Summary"
    h_rows = []
    for c in sorted(core.CLUSTERS):
        ci = core.CLUSTERS.index(c)
        mc1 = d1["cluster"] == ci
        g_diff = float(np.mean(d1["y"][mc1 & (d1["D"] > 0.5)]) - np.mean(d1["y"][mc1 & (d1["D"] < 0.5)]))
        mc2 = (d2["cluster"] == ci) & (d2["D"] > 0.5)
        s_change = float(np.mean(np.mean(d2["y"][mc2, 5:], axis=1) - 0.5 * (d2["y"][mc2, 3] + d2["y"][mc2, 4])))
        mc3_pre = (d3["cluster"] == ci) & (d3["role"] == "RECIPIENT") & (d3["treated"] < 0.5)
        mc3_post = (d3["cluster"] == ci) & (d3["role"] == "RECIPIENT") & (d3["treated"] > 0.5)
        v_growth = float(np.mean(d3["sales"][mc3_post]) - np.mean(d3["sales"][mc3_pre]))
        h_rows.append([
            c, core.CLUSTER_SPECS[c]["name"],
            round(g_diff, 1), round(s_change, 1), round(v_growth, 2),
        ])
    _style_sheet(
        ws_h,
        ["cluster_code", "cluster_name",
         "awarded_vs_non_awarded_va_gap_knok", "enrolled_post_vs_q1_va_change_knok",
         "voucher_recipient_monthly_va_change_knok"],
        h_rows,
        num_fmts=[None, None, "0.0", "0.0", "0.00"],
        widths=[14, 42, 32, 32, 34],
    )
    _save_xlsx(
        wb_h, os.path.join(out_dir, "historical_cluster_program_summary_2024_2026.xlsx"),
        creator="Sverre Mathisen",
        created="2026-12-17T10:15:00Z",
        modified="2026-12-18T14:50:00Z",
    )

    # 11. DISTRACTOR CSV: nordic_trade_fair_travel_expenses_2026.csv (distinct annual events)
    depts = ["Maritime Desk", "Industry Delegation", "Export Secretariat", "Regional Press"]
    with open(os.path.join(out_dir, "nordic_trade_fair_travel_expenses_2026.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["expense_id", "event_month", "trade_fair_name", "secretariat_unit", "delegate_count", "airfare_nok", "booth_rental_nok", "hotel_per_diem_nok"])
        eid_tr = 1
        for m, tf in ANNUAL_TRADE_FAIRS:
            n_teams = int(rng_mess.integers(1, 3))
            chosen_depts = rng_mess.choice(depts, size=n_teams, replace=False)
            for unit in chosen_depts:
                del_n = int(rng_mess.integers(2, 9))
                air = round(del_n * float(rng_mess.uniform(3600.0, 8200.0)), 2)
                booth = round(float(rng_mess.uniform(45000.0, 158000.0)), 2)
                hot = round(del_n * float(rng_mess.uniform(4900.0, 9400.0)), 2)
                w.writerow([f"TRV-2026-{eid_tr:04d}", f"2026-{m:02d}", tf, str(unit), del_n, f"{air:.2f}", f"{booth:.2f}", f"{hot:.2f}"])
                eid_tr += 1

    # 12. DISTRACTOR XLSX: regional_broadband_tower_uptime_2026.xlsx (stable zone tower inventory)
    wb_tw = openpyxl.Workbook()
    ws_tw = wb_tw.active
    ws_tw.title = "Broadband_Uptime_2026"
    tw_rows = []
    cur_towers = {tz: base_n for tz, base_n in TOWER_ZONES}
    for m in range(1, 13):
        for tz, _ in TOWER_ZONES:
            if m in (5, 9) and rng_mess.random() < 0.30:
                cur_towers[tz] += 1
            sites = cur_towers[tz]
            up = round(float(rng_mess.uniform(98.85, 99.98)), 2)
            out_m = int(round((100.0 - up) / 100.0 * 43200))
            maint_nok = round(sites * float(rng_mess.uniform(2200.0, 3400.0)), 2)
            tw_rows.append([f"2026-{m:02d}", tz, sites, up, out_m, maint_nok])
    _style_sheet(
        ws_tw,
        ["month", "coverage_zone", "active_relay_towers", "availability_pct", "cumulative_outage_minutes", "maintenance_cost_nok"],
        tw_rows,
        num_fmts=[None, None, "#,##0", "0.00", "#,##0", "#,##0.00"],
        widths=[11, 22, 20, 17, 24, 22],
    )
    _save_xlsx(
        wb_tw, os.path.join(out_dir, "regional_broadband_tower_uptime_2026.xlsx"),
        creator="Hans Moen",
        created="2026-12-04T09:20:00Z",
        modified="2026-12-05T15:05:00Z",
    )


if __name__ == "__main__":
    generate_pack(os.path.join(TASK_DIR, "target"))
    print("Generated 12 data/spreadsheet files in ag_task6/target/.")
