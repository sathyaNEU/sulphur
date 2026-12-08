#!/usr/bin/env python3
"""Generate the 15 operational and distractor CSV/XLSX pack files for ag_task10 v3.

Every operational table is generated deterministically from core.py (Seed 1097) with:
  - Authentic French industrial calendars (skipping weekends & French public holidays)
  - Chronologically sorted primary IDs
  - Legacy Q1-2024 underwriting branch codes (MR-B1..MR-B7) mapped via branch_code_crosswalk.csv
  - Exact duplicate batch replay rows on primary keys in the three raw claims/pilot CSVs
  - 3 superseded INDICATIVE_2026 quote rows in reinsurance_program_quotes_2027.xlsx
  - 2 unlabelled corporate distractors (mair_real_estate_office_leases_2026.csv, lyon_hq_it_helpdesk_tickets_2026.xlsx)
  - ZERO precomputed modeling columns (no event_id, no u_latent, no cluster loss totals)
  - All XLSX files scrubbed through postprocess.normalize_ooxml with distinct France CET timestamps.
"""
import csv
import datetime as dt
import os
import sys
from zoneinfo import ZoneInfo

import numpy as np
import openpyxl
from openpyxl.styles import Alignment, Font, PatternFill

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
REPO = os.path.dirname(TASK_DIR)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(REPO, ".claude", "skills", "reduce-house-fixes", "scripts", "writers"))

import core  # noqa: E402
import postprocess  # noqa: E402

CET = ZoneInfo("Europe/Paris")

# French statutory public holidays 2019-2026 (fixed + Easter-based)
FR_EASTER = {
    2019: dt.date(2019, 4, 21),
    2020: dt.date(2020, 4, 12),
    2021: dt.date(2021, 4, 4),
    2022: dt.date(2022, 4, 17),
    2023: dt.date(2023, 4, 9),
    2024: dt.date(2024, 3, 31),
    2025: dt.date(2025, 4, 20),
    2026: dt.date(2026, 4, 5),
}


def _french_business_days(year):
    eas = FR_EASTER[year]
    hols = {
        dt.date(year, 1, 1),
        eas + dt.timedelta(days=1),   # Lundi de Paques
        dt.date(year, 5, 1),
        dt.date(year, 5, 8),
        eas + dt.timedelta(days=39),  # Ascension
        eas + dt.timedelta(days=50),  # Lundi de Pentecote
        dt.date(year, 7, 14),
        dt.date(year, 8, 15),
        dt.date(year, 11, 1),
        dt.date(year, 11, 11),
        dt.date(year, 12, 25),
    }
    d = dt.date(year, 1, 1)
    end = dt.date(year, 12, 31)
    out = []
    while d <= end:
        if d.weekday() < 5 and d not in hols:
            out.append(d)
        d += dt.timedelta(days=1)
    return out


def _write_csv(path, fieldnames, rows):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        w.writerows(rows)


def _style_sheet(ws, headers, rows, col_widths=None, num_fmts=None):
    hdr_fill = PatternFill("solid", fgColor="1E3A5F")
    hdr_font = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    body_font = Font(name="Calibri", size=10, color="111827")
    alt_fill = PatternFill("solid", fgColor="F4F7FA")

    ws.append(headers)
    for c_idx in range(1, len(headers) + 1):
        cell = ws.cell(row=1, column=c_idx)
        cell.fill = hdr_fill
        cell.font = hdr_font
        cell.alignment = Alignment(horizontal="center", vertical="center")
    for r_i, row in enumerate(rows, start=2):
        ws.append(row)
        for c_idx in range(1, len(headers) + 1):
            cell = ws.cell(row=r_i, column=c_idx)
            cell.font = body_font
            if r_i % 2 == 1:
                cell.fill = alt_fill
            if num_fmts and c_idx in num_fmts:
                cell.number_format = num_fmts[c_idx]
    if col_widths:
        for col_let, wid in col_widths.items():
            ws.column_dimensions[col_let].width = wid
    ws.freeze_panes = "A2"


def _to_legacy_if_q1_2024(branch_code, date_str):
    if "2024-01-01" <= date_str <= "2024-03-31":
        return core.BRANCH_META[branch_code]["legacy"]
    return branch_code


def _quarter_end_date(year, quarter):
    ends = {1: f"{year}-03-31", 2: f"{year}-06-30", 3: f"{year}-09-30", 4: f"{year}-12-31"}
    return ends[quarter]


def generate_pack(out_dir):
    os.makedirs(out_dir, exist_ok=True)
    _, aux = core.build_spec()
    s1_w = aux["s1_world"]
    s2_w = aux["s2_world"]
    s3_w = aux["s3_world"]
    rng = np.random.default_rng(core.SEED + 7701)

    # 1. branch_code_crosswalk.csv
    xwalk_rows = [
        dict(
            legacy_branch_code=core.BRANCH_META[b]["legacy"],
            branch_code=b,
            branch_name=core.BRANCH_META[b]["name"],
            city=core.BRANCH_META[b]["city"],
            region=core.BRANCH_META[b]["region"],
            migration_effective_date="2024-04-01",
        )
        for b in core.BRANCHES
    ]
    _write_csv(
        os.path.join(out_dir, "branch_code_crosswalk.csv"),
        ["legacy_branch_code", "branch_code", "branch_name", "city", "region", "migration_effective_date"],
        xwalk_rows,
    )

    # 2. xol_treaty_terms_2027.csv (Step 1 layer terms)
    _write_csv(
        os.path.join(out_dir, "xol_treaty_terms_2027.csv"),
        [
            "treaty_section", "peril_scope", "occurrence_basis", "hours_clause_hours",
            "attachment_eur_m", "limit_eur_m", "reinstatements", "effective_year",
        ],
        [
            dict(
                treaty_section="CAT-XOL-2027-L1",
                peril_scope="COMMERCIAL_INDUSTRIAL_PROPERTY",
                occurrence_basis="INDUSTRIAL_CORRIDOR_ZONE_CLUSTER",
                hours_clause_hours=72,
                attachment_eur_m=f"{core.XOL_ATTACH:.2f}",
                limit_eur_m=f"{core.XOL_LIMIT:.2f}",
                reinstatements="UNLIMITED_FREE",
                effective_year=2027,
            )
        ],
    )

    # 3. insured_site_schedule_2019_2027.csv (Step 1 schedules)
    occ_by_branch = {
        "LYON-CHIM": ["CHEMICAL_PROCESS", "PETRO_STORAGE", "SPECIALTY_POLYMER"],
        "MARS-PORT": ["PORT_TERMINAL", "TANK_FARM", "MARITIME_LOGISTICS"],
        "NANT-NAVA": ["DRY_DOCK_FABRICATION", "MARINE_ASSEMBLY", "METAL_HULL_WORKS"],
        "TOUL-AERO": ["AEROSPACE_ASSEMBLY", "PROPULSION_TEST", "COMPOSITE_STRUCTURES"],
        "LILL-TEXT": ["TECHNICAL_TEXTILES", "INDUSTRIAL_WAREHOUSE", "NONWOVEN_MILL"],
        "STRAS-MACH": ["HEAVY_MACHINERY", "TURBINE_FOUNDRY", "INDUSTRIAL_PRESS"],
        "GREN-ELEC": ["SEMICONDUCTOR_FAB", "PRECISION_OPTICS", "CLEANROOM_ELECTRONICS"],
    }
    site_occ = {}
    sched_rows = []
    for yr in range(2019, 2028):
        for r in s1_w["sites_by_year"][yr]:
            sid = r["site_id"]
            if sid not in site_occ:
                opts = occ_by_branch[r["branch"]]
                site_occ[sid] = opts[int(rng.integers(0, len(opts)))]
            sched_rows.append(dict(
                policy_year=yr,
                branch_code=r["branch"],
                zone_cluster_id=r["cluster_id"],
                site_id=sid,
                occupancy_class=site_occ[sid],
                tiv_eur_m=f"{r['tiv_eur_m']:.3f}",
            ))
    _write_csv(
        os.path.join(out_dir, "insured_site_schedule_2019_2027.csv"),
        ["policy_year", "branch_code", "zone_cluster_id", "site_id", "occupancy_class", "tiv_eur_m"],
        sched_rows,
    )

    # 4. site_property_claims_2019_2026.csv (Step 1 raw timestamped claims, NO event_id, Q1-2024 legacy + replays!)
    perils_corr = ["CONVECTIVE_HAIL_WIND", "FLOOD_STORM_SURGE", "REGIONAL_GRID_SURGE"]
    perils_rout = ["LOCAL_PIPE_BURST", "MINOR_ELECTRICAL_FIRE", "WATER_INGRESS"]
    raw_s1 = []
    for cl in s1_w["site_claims"]:
        yr = cl["year"]
        base_dt = dt.datetime(yr, 1, 1, 0, 0, 0)
        ts_dt = base_dt + dt.timedelta(hours=float(cl["hour_of_year"]))
        # Clip inside calendar year (handles leap vs non-leap cleanly)
        max_dt = dt.datetime(yr, 12, 31, 23, 55, 0)
        if ts_dt > max_dt:
            ts_dt = max_dt
        ts_str = ts_dt.strftime("%Y-%m-%d %H:%M:%S")
        date_str = ts_dt.strftime("%Y-%m-%d")
        peril = (
            perils_corr[int(rng.integers(0, len(perils_corr)))]
            if cl["is_corridor"] == 1
            else perils_rout[int(rng.integers(0, len(perils_rout)))]
        )
        raw_s1.append(dict(
            _sort_ts=ts_str,
            loss_timestamp=ts_str,
            policy_year=yr,
            branch_code=_to_legacy_if_q1_2024(cl["branch"], date_str),
            zone_cluster_id=cl["cluster_id"],
            site_id=cl["site_id"],
            peril_group=peril,
            gross_claim_eur_m=f"{cl['gross_claim_eur_m']:.5f}",
            claim_status="SETTLED",
        ))
    raw_s1.sort(key=lambda r: (r["_sort_ts"], r["zone_cluster_id"], r["site_id"]))
    prop_rows = []
    for idx, r in enumerate(raw_s1, start=1):
        rec = {k: v for k, v in r.items() if k != "_sort_ts"}
        rec["claim_id"] = f"PCL-{idx:05d}"
        prop_rows.append(rec)
    # Inject 68 exact duplicate batch replay rows (Layer 1 realistic feed mess)
    dup_idx_1 = sorted(rng.choice(len(prop_rows), size=68, replace=False).tolist())
    prop_out = []
    for i, r in enumerate(prop_rows):
        prop_out.append(r)
        if i in dup_idx_1:
            prop_out.append(dict(r))
    _write_csv(
        os.path.join(out_dir, "site_property_claims_2019_2026.csv"),
        [
            "claim_id", "loss_timestamp", "policy_year", "branch_code",
            "zone_cluster_id", "site_id", "peril_group", "gross_claim_eur_m", "claim_status",
        ],
        prop_out,
    )

    # 5. group_captive_terms_2026.csv (Step 2 parent-group captive terms)
    grp_rows = [
        dict(
            parent_group_id=g,
            parent_group_name=term["name"],
            captive_treaty_type="INURING_AGGREGATE_STOP_LOSS",
            working_claim_cap_keur="250.00",
            attachment_eur_m=f"{term['attach']:.2f}",
            limit_eur_m=f"{term['limit']:.2f}",
            allocation_basis="EXPECTED_WORKING_LOSS_PRO_RATA",
        )
        for g, term in sorted(s2_w["group_terms"].items())
    ]
    _write_csv(
        os.path.join(out_dir, "group_captive_terms_2026.csv"),
        [
            "parent_group_id", "parent_group_name", "captive_treaty_type",
            "working_claim_cap_keur", "attachment_eur_m", "limit_eur_m", "allocation_basis",
        ],
        grp_rows,
    )

    # 6. corporate_group_hierarchy_2019_2027.csv (Step 2 subsidiary ownership + 2024 & 2027 M&A)
    hier_rows = []
    for yr in range(2019, 2028):
        for sub in s2_w["subsidiaries"]:
            g_cur = sub["groups"][yr]
            g_prev = sub["groups"][yr - 1] if yr > 2019 else g_cur
            event_note = "STEADY" if g_cur == g_prev else ("ACQUISITION_CLOSING" if int(g_cur.split("-")[1]) <= 10 or 25 <= int(g_cur.split("-")[1]) <= 27 else "DIVESTITURE_CLOSING")
            hier_rows.append(dict(
                effective_year=yr,
                subsidiary_id=sub["sub_id"],
                branch_code=sub["branch"],
                parent_group_id=g_cur,
                rev_exposure_eur_m=f"{sub['exps'][yr]:.2f}",
                corporate_action=event_note,
            ))
    _write_csv(
        os.path.join(out_dir, "corporate_group_hierarchy_2019_2027.csv"),
        [
            "effective_year", "subsidiary_id", "branch_code",
            "parent_group_id", "rev_exposure_eur_m", "corporate_action",
        ],
        hier_rows,
    )

    # 7. subsidiary_working_losses_2019_2026.csv (LARGE MESSY CSV #1: ~38k-42k individual WORKING_GL claims!)
    # Disaggregate every (year, sub_id) annual working_loss_eur_m into individual claims <= 250 kEUR
    # that sum EXACTLY to working_loss_eur_m (to 1e-5 EUR M = 10 EUR!) so captive_settlement_ledger reconciles 100%!
    bdays = {yr: _french_business_days(yr) for yr in range(2019, 2027)}
    gl_causes = [
        "PREMISES_SLIP_LIABILITY", "CONTRACTOR_PROPERTY_DAMAGE", "PRODUCT_HANDLING_DEFECT",
        "ENVIRONMENTAL_SPILL_MINOR", "LOADING_BAY_COLLISION", "UTILITY_LINE_STRIKE",
    ]
    raw_wcl = []
    for sy in s2_w["sub_year_rows"]:
        yr = sy["year"]
        target_keur = round(sy["working_loss_eur_m"] * 1000.0, 2)  # exact in kEUR (to 0.01 kEUR = 10 EUR)
        if target_keur <= 0.0:
            continue
        # Target ~32 kEUR per working claim -> ~28-40 claims per subsidiary-year (~40,000 total claims!)
        n_cl = max(8, int(round(target_keur / 32.0)))
        # Ensure target_keur / n_cl <= 160 kEUR so cap <= 250 kEUR holds effortlessly
        while target_keur / n_cl > 155.0:
            n_cl += 4
        raw_weights = rng.lognormal(0.0, 0.58, size=n_cl)
        amts = (raw_weights / np.sum(raw_weights)) * target_keur
        # Iteratively clip any individual claim above 245 kEUR and redistribute excess cleanly
        for _ in range(15):
            over_mask = amts > 245.0
            if not np.any(over_mask):
                break
            excess = float(np.sum(amts[over_mask] - 245.0))
            amts[over_mask] = 245.0
            under_mask = amts < 230.0
            if np.any(under_mask):
                amts[under_mask] += excess * (amts[under_mask] / np.sum(amts[under_mask]))
        # Round to 0.01 kEUR and absorb rounding penny on the largest non-capped claim
        amts_r = np.round(amts, 2)
        diff = round(target_keur - float(np.sum(amts_r)), 2)
        if abs(diff) > 0:
            cand = np.where((amts_r + diff <= 249.50) & (amts_r + diff >= 1.00))[0]
            fix_i = int(cand[0]) if len(cand) > 0 else int(np.argmax(amts_r))
            amts_r[fix_i] = round(float(amts_r[fix_i]) + diff, 2)
        assert abs(float(np.sum(amts_r)) - target_keur) < 1e-6, (float(np.sum(amts_r)), target_keur)
        assert float(np.max(amts_r)) <= 250.0, float(np.max(amts_r))

        yr_days = bdays[yr]
        day_choices = rng.integers(0, len(yr_days), size=n_cl)
        cause_choices = rng.integers(0, len(gl_causes), size=n_cl)
        for k_i in range(n_cl):
            d_str = yr_days[int(day_choices[k_i])].isoformat()
            raw_wcl.append(dict(
                loss_date=d_str,
                policy_year=yr,
                branch_code=_to_legacy_if_q1_2024(sy["branch"], d_str),
                subsidiary_id=sy["sub_id"],
                claim_layer="WORKING_GL",
                cause_code=gl_causes[int(cause_choices[k_i])],
                settled_loss_keur=f"{amts_r[k_i]:.2f}",
                claim_status="SETTLED",
            ))

    raw_wcl.sort(key=lambda r: (r["loss_date"], r["subsidiary_id"], r["cause_code"]))
    wcl_rows = []
    for idx, r in enumerate(raw_wcl, start=1):
        rec = dict(working_claim_id=f"WCL-{idx:06d}", **r)
        wcl_rows.append(rec)
    # Inject 195 exact duplicate batch replay rows
    dup_idx_2 = set(rng.choice(len(wcl_rows), size=195, replace=False).tolist())
    wcl_out = []
    for i, r in enumerate(wcl_rows):
        wcl_out.append(r)
        if i in dup_idx_2:
            wcl_out.append(dict(r))
    _write_csv(
        os.path.join(out_dir, "subsidiary_working_losses_2019_2026.csv"),
        [
            "working_claim_id", "loss_date", "policy_year", "branch_code",
            "subsidiary_id", "claim_layer", "cause_code", "settled_loss_keur", "claim_status",
        ],
        wcl_out,
    )

    # 8. captive_settlement_ledger_2019_2026.csv (Step 2 realized historical parent-group captive settlements, ZERO 2027!)
    led_rows = []
    for r in sorted(s2_w["group_year_rows"], key=lambda x: (x["year"], x["parent_group_id"])):
        term = s2_w["group_terms"][r["parent_group_id"]]
        led_rows.append(dict(
            settlement_year=r["year"],
            parent_group_id=r["parent_group_id"],
            total_exposure_eur_m=f"{r['total_exposure_eur_m']:.3f}",
            group_working_loss_eur_m=f"{r['group_working_loss_eur_m']:.5f}",
            attachment_eur_m=f"{term['attach']:.2f}",
            limit_eur_m=f"{term['limit']:.2f}",
            captive_recovery_eur_m=f"{r['captive_recovery_eur_m']:.5f}",
        ))
    _write_csv(
        os.path.join(out_dir, "captive_settlement_ledger_2019_2026.csv"),
        [
            "settlement_year", "parent_group_id", "total_exposure_eur_m",
            "group_working_loss_eur_m", "attachment_eur_m", "limit_eur_m", "captive_recovery_eur_m",
        ],
        led_rows,
    )

    # 9. machinery_plant_register_2026.csv (Step 3 1,440 insured plants)
    plant_rows = [
        dict(
            plant_id=p["plant_id"],
            branch_code=p["branch"],
            district_id=p["district_id"],
            machinery_class=p["mach_class"],
            plant_age_yrs=p["plant_age_yrs"],
            commissioning_year=2026 - p["plant_age_yrs"],
            machinery_tiv_eur_m=f"{p['machinery_tiv_eur_m']:.3f}",
        )
        for p in sorted(s3_w["plants"], key=lambda x: x["plant_id"])
    ]
    _write_csv(
        os.path.join(out_dir, "machinery_plant_register_2026.csv"),
        [
            "plant_id", "branch_code", "district_id", "machinery_class",
            "plant_age_yrs", "commissioning_year", "machinery_tiv_eur_m",
        ],
        plant_rows,
    )

    # 10. pilot_subsidy_waves_2021_2026.csv (Step 3 district wave calendar)
    dist_info = {}
    for p in s3_w["plants"]:
        dist_info[p["district_id"]] = (p["branch"], p["wave2025_high"])
    wave_rows = []
    for dist_id in sorted(dist_info):
        b, is_w25 = dist_info[dist_id]
        wave_rows.append(dict(
            district_id=dist_id,
            branch_code=b,
            voucher_pilot_2021_2024="RANDOMIZED_PLANT_VOUCHER_50PCT",
            prereq_trial_2025="HIGH_COMPLIANCE_PREREQUISITE" if is_w25 == 1 else "STANDARD_VOLUNTARY_CONTROL",
            renewal_2026_status="PRE_RENEWAL_BASELINE",
            voucher_rebate_keur="18.00",
        ))
    _write_csv(
        os.path.join(out_dir, "pilot_subsidy_waves_2021_2026.csv"),
        [
            "district_id", "branch_code", "voucher_pilot_2021_2024",
            "prereq_trial_2025", "renewal_2026_status", "voucher_rebate_keur",
        ],
        wave_rows,
    )

    # 11. machinery_breakdown_pilot_2021_2026.csv (LARGE MESSY CSV #2: 34,560 clean + 165 exact duplicate replays!)
    raw_mbp = []
    for r in s3_w["plant_qtr_rows"]:
        qend = _quarter_end_date(r["year"], r["quarter"])
        raw_mbp.append(dict(
            quarter_end_date=qend,
            policy_year=r["year"],
            quarter=f"Q{r['quarter']}",
            wave_code=r["wave"],
            branch_code=_to_legacy_if_q1_2024(r["branch"], qend),
            district_id=r["district_id"],
            plant_id=r["plant_id"],
            machinery_class=r["mach_class"],
            machinery_tiv_eur_m=f"{r['machinery_tiv_eur_m']:.3f}",
            subsidy_voucher_offered=r["subsidy_voucher_offered"],
            sensor_installed=r["sensor_installed"],
            ceded_mb_loss_eur_m=f"{r['ceded_mb_loss_eur_m']:.6f}",
        ))
    raw_mbp.sort(key=lambda r: (r["quarter_end_date"], r["plant_id"]))
    mbp_rows = [dict(pilot_record_id=f"MBP-{idx:06d}", **r) for idx, r in enumerate(raw_mbp, start=1)]
    dup_idx_3 = set(rng.choice(len(mbp_rows), size=165, replace=False).tolist())
    mbp_out = []
    for i, r in enumerate(mbp_rows):
        mbp_out.append(r)
        if i in dup_idx_3:
            mbp_out.append(dict(r))
    _write_csv(
        os.path.join(out_dir, "machinery_breakdown_pilot_2021_2026.csv"),
        [
            "pilot_record_id", "quarter_end_date", "policy_year", "quarter", "wave_code",
            "branch_code", "district_id", "plant_id", "machinery_class", "machinery_tiv_eur_m",
            "subsidy_voucher_offered", "sensor_installed", "ceded_mb_loss_eur_m",
        ],
        mbp_out,
    )

    # 12. branch_endorsement_rollout_2027.xlsx (Step 3 2027 mandatory IoT targets + machinery TIV)
    wb_iot = openpyxl.Workbook()
    ws_iot = wb_iot.active
    ws_iot.title = "IoT_Rollout_2027"
    iot_rows = []
    for b in core.BRANCHES:
        n_pl = sum(1 for p in s3_w["plants"] if p["branch"] == b)
        iot_rows.append([
            b,
            core.BRANCH_META[b]["name"],
            n_pl,
            round(s3_w["tiv_2027_obs"][b], 3),
            core.BRANCH_META[b]["s3_p2027"],
            "MANDATORY_RENEWAL_2027",
            "2027-01-01",
        ])
    _style_sheet(
        ws_iot,
        [
            "branch_code", "branch_name", "insured_plant_count_2027",
            "machinery_tiv_2027_eur_m", "mandatory_compliance_target_2027",
            "endorsement_status", "effective_date",
        ],
        iot_rows,
        col_widths={"A": 14, "B": 36, "C": 22, "D": 24, "E": 28, "F": 24, "G": 14},
        num_fmts={3: "#,##0", 4: "#,##0.000", 5: "0.0%"},
    )
    iot_path = os.path.join(out_dir, "branch_endorsement_rollout_2027.xlsx")
    wb_iot.save(iot_path)
    postprocess.normalize_ooxml(
        iot_path,
        creator="Laetitia Teixeira",
        last_by="Isabelle Barre",
        company="Mutuelle d'Assurance Industrielle du Rhone",
        created="2026-12-15T10:20:00Z",
        modified="2026-12-15T15:45:00Z",
        excel=True,
    )

    # 13. reinsurance_program_quotes_2027.xlsx (Combine: 7 FIRM_2027 quotes + 3 superseded INDICATIVE_2026 rows!)
    wb_q = openpyxl.Workbook()
    ws_q = wb_q.active
    ws_q.title = "Renewal_Quotes_2027"
    quote_rows = [
        # 3 superseded INDICATIVE_2026 preliminary broker indications (must be excluded by quote_status = FIRM_2027!)
        ["QT-2026-IND-01", "LYON-CHIM", core.BRANCH_META["LYON-CHIM"]["name"], "INDICATIVE_2026", "2026-10-14", 11.45, "Helvetia Re Paris Desk", "Superseded autumn broker indication"],
        ["QT-2026-IND-02", "NANT-NAVA", core.BRANCH_META["NANT-NAVA"]["name"], "INDICATIVE_2026", "2026-10-14", 6.95, "Helvetia Re Paris Desk", "Superseded autumn broker indication"],
        ["QT-2026-IND-03", "TOUL-AERO", core.BRANCH_META["TOUL-AERO"]["name"], "INDICATIVE_2026", "2026-10-14", 10.60, "Helvetia Re Paris Desk", "Superseded autumn broker indication"],
    ]
    for idx_q, b in enumerate(core.BRANCHES, start=1):
        quote_rows.append([
            f"QT-2027-FRM-{idx_q:02d}",
            b,
            core.BRANCH_META[b]["name"],
            "FIRM_2027",
            "2026-12-16",
            core.BRANCH_META[b]["firm_cost_2027"],
            "SCOR / Hannover Re Lead Panel",
            "Binding 1 Jan 2027 placement slip quote",
        ])
    _style_sheet(
        ws_q,
        [
            "quote_id", "branch_code", "branch_name", "quote_status",
            "quote_date", "net_program_cost_eur_m", "lead_reinsurer_panel", "notes",
        ],
        quote_rows,
        col_widths={"A": 18, "B": 14, "C": 36, "D": 18, "E": 14, "F": 22, "G": 28, "H": 36},
        num_fmts={6: "#,##0.00"},
    )
    q_path = os.path.join(out_dir, "reinsurance_program_quotes_2027.xlsx")
    wb_q.save(q_path)
    postprocess.normalize_ooxml(
        q_path,
        creator="Alphonse Perret",
        last_by="Valentine Morvan",
        company="Mutuelle d'Assurance Industrielle du Rhone",
        created="2026-12-16T09:05:00Z",
        modified="2026-12-16T14:30:00Z",
        excel=True,
    )

    # 14. Unlabelled Corporate Distractor CSV: mair_real_estate_office_leases_2026.csv
    offices = [
        ("OFF-LYON-HQ", "Lyon Part-Dieu", "17 Rue du Docteur Bouchut", 2840, 62400.0, "2031-06-30"),
        ("OFF-MARS-AG", "Marseille Joliette", "40 Boulevard de Dunkerque", 740, 17850.0, "2029-12-31"),
        ("OFF-NANT-AG", "Nantes EuroNantes", "12 Mail Pablo Picasso", 610, 13420.0, "2028-09-30"),
        ("OFF-TOUL-AG", "Toulouse Compans", "8 Esplanade Compans-Caffarelli", 690, 15180.0, "2030-03-31"),
        ("OFF-LILL-AG", "Lille Euralille", "253 Boulevard de Leeds", 580, 12760.0, "2029-06-30"),
        ("OFF-STRAS-AG", "Strasbourg Wacken", "4 Avenue Herrenschmidt", 520, 11440.0, "2028-12-31"),
        ("OFF-GREN-AG", "Grenoble Europole", "15 Rue des Martyrs", 560, 12180.0, "2030-06-30"),
    ]
    lease_rows = []
    for m_i in range(1, 13):
        m_str = f"2026-{m_i:02d}-01"
        for oid, city, addr, sqm, rent, exp_d in offices:
            elec = round(float(sqm * rng.uniform(0.95, 1.45)), 2)
            maint = round(float(sqm * rng.uniform(1.80, 2.60)), 2)
            lease_rows.append(dict(
                billing_month=m_str,
                office_id=oid,
                city=city,
                street_address=addr,
                leased_sqm=sqm,
                monthly_rent_eur=f"{rent:.2f}",
                utilities_eur=f"{elec:.2f}",
                building_charges_eur=f"{maint:.2f}",
                lease_expiry_date=exp_d,
            ))
    _write_csv(
        os.path.join(out_dir, "mair_real_estate_office_leases_2026.csv"),
        [
            "billing_month", "office_id", "city", "street_address", "leased_sqm",
            "monthly_rent_eur", "utilities_eur", "building_charges_eur", "lease_expiry_date",
        ],
        lease_rows,
    )

    # 15. Unlabelled Corporate Distractor XLSX: lyon_hq_it_helpdesk_tickets_2026.xlsx
    wb_it = openpyxl.Workbook()
    ws_it = wb_it.active
    ws_it.title = "IT_Helpdesk_2026"
    it_cats = ["VPN_TOKEN_RESET", "LAPTOP_IMAGING", "PRINTER_TONER", "VOIP_HEADSET", "M365_ACCESS", "CONFERENCE_AV"]
    it_rows = []
    b26 = _french_business_days(2026)
    for t_i in range(1, 241):
        d_t = b26[int(rng.integers(0, len(b26)))].isoformat()
        cat = it_cats[int(rng.integers(0, len(it_cats)))]
        res_h = round(float(rng.lognormal(1.2, 0.55)), 1)
        it_rows.append([
            f"IT-2026-{t_i:04d}",
            d_t,
            offices[int(rng.integers(0, len(offices)))][0],
            cat,
            "P3_STANDARD" if res_h > 4.0 else "P2_NORMAL",
            res_h,
            "CLOSED",
        ])
    it_rows.sort(key=lambda r: r[1])
    for idx_t, r in enumerate(it_rows, start=1):
        r[0] = f"IT-2026-{idx_t:04d}"
    _style_sheet(
        ws_it,
        ["ticket_id", "opened_date", "office_id", "issue_category", "priority", "resolution_hours", "status"],
        it_rows,
        col_widths={"A": 16, "B": 14, "C": 14, "D": 22, "E": 14, "F": 18, "G": 12},
        num_fmts={6: "0.0"},
    )
    it_path = os.path.join(out_dir, "lyon_hq_it_helpdesk_tickets_2026.xlsx")
    wb_it.save(it_path)
    postprocess.normalize_ooxml(
        it_path,
        creator="Guy Michaud",
        last_by="Lucas Voisin",
        company="Mutuelle d'Assurance Industrielle du Rhone",
        created="2026-12-19T08:30:00Z",
        modified="2026-12-19T13:15:00Z",
        excel=True,
    )

    print(
        f"Generated 15 pack CSV/XLSX files in {out_dir} "
        f"(prop_claims={len(prop_out)}, working_claims={len(wcl_out)}, mb_pilot={len(mbp_out)})."
    )


if __name__ == "__main__":
    generate_pack(os.path.join(TASK_DIR, "target"))
