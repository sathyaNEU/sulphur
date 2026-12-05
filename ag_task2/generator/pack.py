"""Materialize all CSV and XLSX files in ag_task2/target/ deterministically from core.py (Seed 2022).

Produces 12 realistic Austrian business-register CSV/XLSX extracts plus 2 unlabelled distractors,
preserving exact mathematical fidelity with core.simulate_world(SEED) while modeling authentic
statistical-office Layer 1 processes (legacy ST-01..ST-07 codes, superseded Q2 amendment drafts,
mixed Austrian DD.MM.YYYY / ISO dates on Austrian business days, realistic administrative IDs and
shuffled extract rows).
"""
import csv
import datetime as dt
import os

import numpy as np
import openpyxl
from openpyxl.styles import Alignment, Font, PatternFill

import core as C

ORG = "Landesamt Steiermark-Nord"
AS_OF = "2027-01-18"
PEOPLE = {
    "director": "Lena Rinner",
    "method": "Nelly Kurz",
    "etl": "Raphael Grill",
    "field": "Liliane Brandtner",
    "grants": "Mariam Leonhartsberger",
    "audit": "Michelle Berger",
    "transport": "Kerstin Hofbauer",
}

DIST_NAMES = {
    "GRAZ-ST": "Graz-Stadt & Umgebung",
    "LEOB-MT": "Leoben & Murtal-Ost",
    "BRUC-MZ": "Bruck-Muerzzuschlag",
    "MURT-OB": "Murau & Obersteiermark-West",
    "LIEZ-EN": "Liezen & Ennstal",
    "WEIZ-OS": "Weiz & Oststeiermark",
    "HART-FU": "Hartberg-Fuerstenfeld",
}

NUTS3_REF = {
    "GRAZ-ST": "AT221",
    "LEOB-MT": "AT223",
    "BRUC-MZ": "AT223-E",
    "MURT-OB": "AT226",
    "LIEZ-EN": "AT222",
    "WEIZ-OS": "AT224",
    "HART-FU": "AT224-E",
}

GRANT_BASE_EUR_M = {
    "GRAZ-ST": 11.84,
    "LEOB-MT": 8.92,
    "BRUC-MZ": 7.64,
    "MURT-OB": 6.48,
    "LIEZ-EN": 7.15,
    "WEIZ-OS": 7.42,
    "HART-FU": 4.68,
}

LEGACY_CODE = {
    "GRAZ-ST": "ST-01",
    "LEOB-MT": "ST-02",
    "BRUC-MZ": "ST-03",
    "MURT-OB": "ST-04",
    "LIEZ-EN": "ST-05",
    "WEIZ-OS": "ST-06",
    "HART-FU": "ST-07",
}

FILES = {
    "court": "commercial_court_register_2026.csv",
    "canvass": "area_frame_canvass_2026.csv",
    "cand": "linkage_candidate_pairs_2026.csv",
    "ver_fb": "verified_fbnr_pairs_2026.csv",
    "unlk": "unlinked_distinct_pairs_2026.csv",
    "tr_hist": "payroll_spell_transitions_2022_2025.csv",
    "dorm26": "dormant_payroll_pool_2026.csv",
    "xwalk": "district_code_crosswalk.csv",
    "lic_sum": "municipal_trade_license_summary_2026.csv",
    "macro_xlsx": "district_macro_outlook_2027.xlsx",
    # Unlabelled distractors (listed only in metadata.json)
    "dist_tour": "styria_tourism_bednights_2026.csv",
    "dist_tax": "municipal_property_tax_receipts_2026.xlsx",
}

# Austrian 2026 national public holidays (excluded from court filing & field canvass dates)
AT_HOLIDAYS_2026 = {
    dt.date(2026, 1, 1), dt.date(2026, 1, 6), dt.date(2026, 4, 6),
    dt.date(2026, 5, 1), dt.date(2026, 5, 14), dt.date(2026, 5, 25),
    dt.date(2026, 6, 4), dt.date(2026, 8, 15), dt.date(2026, 10, 26),
    dt.date(2026, 11, 1), dt.date(2026, 12, 8), dt.date(2026, 12, 24),
    dt.date(2026, 12, 25), dt.date(2026, 12, 26),
}


def _business_days(start_d, end_d):
    days = []
    cur = start_d
    while cur <= end_d:
        if cur.weekday() < 5 and cur not in AT_HOLIDAYS_2026:
            days.append(cur)
        cur += dt.timedelta(days=1)
    return days


def _write_csv(path, headers, rows):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(headers)
        w.writerows(rows)
    return len(rows)


def _style_sheet(ws, widths):
    hdr_fill = PatternFill("solid", fgColor="1E3A5F")
    hdr_font = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    body_font = Font(name="Calibri", size=10, color="1F2937")
    for cell in ws[1]:
        cell.fill = hdr_fill
        cell.font = hdr_font
        cell.alignment = Alignment(horizontal="center", vertical="center")
    for row in ws.iter_rows(min_row=2):
        for cell in row:
            cell.font = body_font
    for idx, w in enumerate(widths, 1):
        ws.column_dimensions[openpyxl.utils.get_column_letter(idx)].width = w
    ws.freeze_panes = "A2"


def build(target_dir, world=None):
    os.makedirs(target_dir, exist_ok=True)
    data = world if world is not None else C.simulate_world(C.SEED)
    rng = np.random.default_rng(C.SEED + 55)
    counts = {}

    # 1. district_code_crosswalk.csv (authentic Styria NUTS-3 references)
    xw_rows = []
    for d in C.DISTRICTS:
        xw_rows.append([
            d, LEGACY_CODE[d], DIST_NAMES[d], NUTS3_REF[d], "ACTIVE", "2024-01-01",
        ])
    counts["xwalk"] = _write_csv(
        os.path.join(target_dir, FILES["xwalk"]),
        ["district_id", "legacy_district_code", "district_name", "nuts3_code", "status", "effective_from"],
        xw_rows,
    )

    # 2. commercial_court_register_2026.csv & area_frame_canvass_2026.csv
    #    Assign chronological registration IDs by incorporation year + organic Austrian business days + shuffled extract order
    legal_forms = ["GmbH", "e.U.", "KG", "OG", "GmbH & Co KG"]
    q2_days = _business_days(dt.date(2026, 6, 8), dt.date(2026, 6, 30))
    ye_days = _business_days(dt.date(2026, 12, 11), dt.date(2026, 12, 30))
    canv_days = _business_days(dt.date(2026, 4, 1), dt.date(2026, 10, 30))

    # Build active firm tuples first so FB- numbers follow chronological incorporation_year order
    firms = []
    for di, d in enumerate(C.DISTRICTS):
        sd = data["s1"][d]
        dp = C.DIST_PARAMS[d]
        use_legacy = (di in (1, 4))
        raw_d = LEGACY_CODE[d] if use_legacy else d
        for a_i, age in enumerate(C.AGES):
            inc_yr = 2026 - int(age)
            n_reg = int(sd["n_reg_age"][a_i])
            n_samp = int(sd["n_canv_samp"][a_i])
            k_found = int(sd["k_canv_found"][a_i])
            samp_flags = np.zeros(n_reg, dtype=np.int8)
            samp_flags[:n_samp] = 1
            rng.shuffle(samp_flags)
            found_flags = np.zeros(n_samp, dtype=np.int8)
            found_flags[:k_found] = 1
            rng.shuffle(found_flags)
            f_ptr = 0
            secs = rng.choice(C.SECTORS, size=n_reg, p=dp["sec_mix"])
            for j in range(n_reg):
                in_canv = int(samp_flags[j])
                obs = int(found_flags[f_ptr]) if in_canv else -1
                if in_canv:
                    f_ptr += 1
                firms.append((inc_yr, float(rng.random()), di, d, raw_d, secs[j], in_canv, obs))

    # Sort chronologically by incorporation year (with random within-year order) to assign authentic FB- IDs
    firms.sort(key=lambda x: (x[0], x[1]))

    court_rows = []
    canv_rows = []
    dist_eids = {d: [] for d in C.DISTRICTS}
    canv_seq = 1
    for seq_i, (inc_yr, _rkey, di, d, raw_d, sec, in_canv, obs) in enumerate(firms, start=1):
        eid = f"FB-{140000 + seq_i:06d}"
        dist_eids[d].append(eid)
        lf = legal_forms[int(rng.integers(0, len(legal_forms)))]
        if rng.random() < 0.042:
            d_q2 = q2_days[int(rng.integers(0, len(q2_days)))]
            court_rows.append([
                eid, raw_d, str(inc_yr), lf, sec,
                d_q2.strftime("%d.%m.%Y") if (di % 2 == 0) else d_q2.isoformat(),
                "V1", "SUPERSEDED",
            ])
        d_ye = ye_days[int(rng.integers(0, len(ye_days)))]
        court_rows.append([
            eid, raw_d, str(inc_yr), lf, sec,
            d_ye.strftime("%d.%m.%Y") if (di % 2 == 1 and seq_i % 3 == 0) else d_ye.isoformat(),
            "V2", "ACTIVE",
        ])
        if in_canv == 1:
            c_dt = canv_days[int(rng.integers(0, len(canv_days)))]
            blk = f"BLK-{d[:4]}-{int(rng.integers(101, 499))}"
            canv_rows.append([
                f"CNV-{canv_seq:06d}", eid, d, str(inc_yr), blk,
                c_dt.isoformat(), "LOCATED_TRADING" if obs == 1 else "NOT_LOCATED", "Y" if obs == 1 else "N",
            ])
            canv_seq += 1

    # Shuffle extract row ordering (realistic database export order)
    perm_c = rng.permutation(len(court_rows))
    court_rows = [court_rows[i] for i in perm_c]
    perm_v = rng.permutation(len(canv_rows))
    canv_rows = [canv_rows[i] for i in perm_v]

    counts["court"] = _write_csv(
        os.path.join(target_dir, FILES["court"]),
        ["enterprise_id", "district_code", "incorporation_year", "legal_form", "sector_code",
         "filing_snapshot_date", "version_tag", "record_status"],
        court_rows,
    )
    counts["canvass"] = _write_csv(
        os.path.join(target_dir, FILES["canvass"]),
        ["canvass_id", "enterprise_id", "district_id", "incorporation_year", "postal_block_id",
         "inspection_date", "field_disposition", "physically_located_flag"],
        canv_rows,
    )

    # 3. Cross-register linkage QA extracts with authentic administrative IDs, NACE divisions, and shuffled rows
    cand_rows = []
    ver_rows = []
    unlk_rows = []
    nace_divs = ["C25", "C28", "F41", "F43", "G46", "G47", "H49", "I55", "I56", "J62", "M70", "M71"]
    batches = ["QA-2026-Q1", "QA-2026-Q2", "QA-2026-Q3", "QA-2026-Q4"]

    n_ver_tot = data["s2_ver"]["n_ver"]
    ver_conf_arr = np.zeros(n_ver_tot, dtype=np.int8)
    ver_conf_arr[:data["s2_ver"]["k_conf"]] = 1
    rng.shuffle(ver_conf_arr)
    v_ptr = 0
    lic_seq = 500001

    for d in C.DISTRICTS:
        sd = data["s2"][d]
        eids_d = dist_eids[d]
        n_e = len(eids_d)
        n_key = sd["n_keyed_dup"]
        for _ in range(n_key):
            cf = int(ver_conf_arr[v_ptr])
            v_ptr += 1
            c_ref = eids_d[int(rng.integers(0, n_e))]
            l_ref = f"GWR-{d[:2]}-{lic_seq:06d}"
            lic_seq += 1
            ver_rows.append([
                "", d, c_ref, l_ref, f"FBNR-{100000 + v_ptr}",
                "PARK" if rng.random() < 0.35 else "NON_PARK",
                nace_divs[int(rng.integers(0, len(nace_divs)))],
                "Y" if cf == 1 else "N", "VERIFIED_KEY_MATCH",
            ])

        for st in ("PARK", "NON_PARK"):
            s = sd["strata"][st]
            c_flags = np.zeros(s["n_cand"], dtype=np.int8)
            c_flags[:s["k_cand_conf"]] = 1
            rng.shuffle(c_flags)
            for k in range(s["n_cand"]):
                fs_sc = float(np.clip(s["fs_indep_pi"] + rng.normal(0.0, 0.018), 0.78, 0.995))
                c_ref = eids_d[int(rng.integers(0, n_e))]
                l_ref = f"GWR-{d[:2]}-{lic_seq:06d}"
                lic_seq += 1
                cand_rows.append([
                    "", d, c_ref, l_ref, st,
                    nace_divs[int(rng.integers(0, len(nace_divs)))],
                    "Y", "Y", "Y", f"{fs_sc:.4f}",
                    "Y" if int(c_flags[k]) == 1 else "N",
                    batches[int(rng.integers(0, len(batches)))],
                ])

            u_flags = np.zeros(s["n_unlk"], dtype=np.int8)
            u_flags[:s["k_unlk_conf"]] = 1
            rng.shuffle(u_flags)
            for k in range(s["n_unlk"]):
                c_ref = eids_d[int(rng.integers(0, n_e))]
                l_ref = f"GWR-{d[:2]}-{lic_seq:06d}"
                lic_seq += 1
                unlk_rows.append([
                    "", d, c_ref, l_ref, st,
                    nace_divs[int(rng.integers(0, len(nace_divs)))],
                    "Y" if int(u_flags[k]) == 1 else "N",
                    batches[int(rng.integers(0, len(batches)))],
                ])

    # Shuffle linkage tables and assign sequential extract IDs post-shuffle
    for rows_lst, prefix, pad in [(cand_rows, "PAIR", 6), (ver_rows, "VER", 5), (unlk_rows, "UNLK", 6)]:
        perm = rng.permutation(len(rows_lst))
        shuffled = [rows_lst[i] for i in perm]
        for i, row in enumerate(shuffled, start=1):
            row[0] = f"{prefix}-{i:0{pad}d}"
        rows_lst[:] = shuffled

    counts["cand"] = _write_csv(
        os.path.join(target_dir, FILES["cand"]),
        ["pair_id", "district_id", "court_ref_id", "license_ref_id", "industrial_park_zone", "nace_division",
         "surname_soundex_match", "trade_sector_match", "postal_prefix_match", "linkage_score",
         "bic_birth_conflict_flag", "review_batch_id"],
        cand_rows,
    )
    counts["ver_fb"] = _write_csv(
        os.path.join(target_dir, FILES["ver_fb"]),
        ["verified_pair_id", "district_id", "court_ref_id", "license_ref_id", "verified_fbnr_key",
         "industrial_park_zone", "nace_division", "bic_birth_conflict_flag", "match_basis"],
        ver_rows,
    )
    counts["unlk"] = _write_csv(
        os.path.join(target_dir, FILES["unlk"]),
        ["unlinked_pair_id", "district_id", "court_ref_id", "license_ref_id", "industrial_park_zone",
         "nace_division", "bic_birth_conflict_flag", "review_batch_id"],
        unlk_rows,
    )

    # 4. payroll_spell_transitions_2022_2025.csv & dormant_payroll_pool_2026.csv
    h = data["s3_hist"]
    tr_rows = []
    for idx in range(len(h["y"])):
        di = int(h["dist"][idx])
        d = C.DISTRICTS[di]
        yi = (idx % (4 * 900)) // 900
        yr_t = 2023 + yi
        tr_rows.append([
            "",
            LEGACY_CODE[d] if yr_t <= 2024 else d,
            str(yr_t),
            C.SECTORS[int(h["sec"][idx])],
            str(int(h["rep"][idx])),
            str(int(h["dur"][idx])),
            f"{h['mac'][idx]:.4f}",
            "Y" if int(h["y"][idx]) == 1 else "N",
        ])
    perm_t = rng.permutation(len(tr_rows))
    tr_rows = [tr_rows[i] for i in perm_t]
    for i, row in enumerate(tr_rows, start=1):
        row[0] = f"SPL-{i:06d}"
    counts["tr_hist"] = _write_csv(
        os.path.join(target_dir, FILES["tr_hist"]),
        ["spell_id", "district_code", "target_year", "sector_code", "prior_reactivation_spells",
         "dormancy_quarters", "district_macro_demand_idx", "reactivated_in_target_year"],
        tr_rows,
    )

    dorm_rows = []
    for d in C.DISTRICTS:
        sp = data["s3_pool"][d]
        for k in range(len(sp["sec"])):
            dorm_rows.append([
                "", d, C.SECTORS[int(sp["sec"][k])],
                str(int(sp["rep"][k])), str(int(sp["dur"][k])), "2026-12-30",
            ])
    perm_d = rng.permutation(len(dorm_rows))
    dorm_rows = [dorm_rows[i] for i in perm_d]
    for i, row in enumerate(dorm_rows, start=1):
        row[0] = f"DRM-{i:06d}"
    counts["dorm26"] = _write_csv(
        os.path.join(target_dir, FILES["dorm26"]),
        ["dormant_firm_id", "district_id", "sector_code", "prior_reactivation_spells",
         "dormancy_quarters", "snapshot_date"],
        dorm_rows,
    )

    # 5. municipal_trade_license_summary_2026.csv
    lic_rows = []
    for d in C.DISTRICTS:
        dp = C.DIST_PARAMS[d]
        raw_court = int(np.sum(data["s1"][d]["n_reg_age"]))
        raw_lic = int(round(raw_court * rng.uniform(0.84, 0.96)))
        lic_rows.append([d, DIST_NAMES[d], str(raw_court), str(raw_lic), str(dp["n_dorm_2026"]), "2026-12-30"])
    counts["lic_sum"] = _write_csv(
        os.path.join(target_dir, FILES["lic_sum"]),
        ["district_id", "district_name", "raw_court_filings_2026", "raw_municipal_licenses_2026",
         "year_end_dormant_payroll_pool", "as_of_date"],
        lic_rows,
    )

    # 6. district_macro_outlook_2027.xlsx
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "District_Outlook_2027"
    ws.append([
        "district_id", "district_name", "projected_new_incorporations_2027",
        "macro_demand_growth_2027", "grant_allocation_base_eur_m",
    ])
    for d in C.DISTRICTS:
        dp = C.DIST_PARAMS[d]
        ws.append([
            d, DIST_NAMES[d], int(dp["new_2027"]), round(float(dp["macro_2027"]), 4),
            GRANT_BASE_EUR_M[d],
        ])
    _style_sheet(ws, [14, 30, 32, 26, 26])

    ws2 = wb.create_sheet("Grant_Tier_Thresholds")
    ws2.append(["parameter_code", "description", "value", "unit", "standard_reference"])
    ws2.append(["TIER_EXPANSION_MIN", "Expansion Grant Tier lower threshold (inclusive)", int(C.TIER_LINES[1]), "enterprises", "STMK-REG-2027 Sec 4.1"])
    ws2.append(["TIER_MAINTENANCE_MIN", "Maintenance Grant Tier lower threshold (inclusive)", int(C.TIER_LINES[0]), "enterprises", "STMK-REG-2027 Sec 4.1"])
    _style_sheet(ws2, [24, 52, 12, 16, 26])
    wb.save(os.path.join(target_dir, FILES["macro_xlsx"]))
    counts["macro_xlsx"] = len(C.DISTRICTS)

    # 7. Unlabelled Distractor 1: styria_tourism_bednights_2026.csv
    tour_rows = []
    for m in range(1, 13):
        seas = 1.45 if m in (1, 2, 7, 8, 12) else 0.85
        for d in C.DISTRICTS:
            base = 240000 if d == "LIEZ-EN" else (180000 if d == "GRAZ-ST" else 65000)
            bn = int(round(base * seas * rng.uniform(0.92, 1.08)))
            arr = int(round(bn / rng.uniform(2.4, 3.6)))
            tour_rows.append([f"2026-{m:02d}", d, str(arr), str(bn), f"{bn / max(1, arr):.2f}"])
    counts["dist_tour"] = _write_csv(
        os.path.join(target_dir, FILES["dist_tour"]),
        ["year_month", "district_id", "guest_arrivals", "overnight_bednights", "avg_stay_nights"],
        tour_rows,
    )

    # 8. Unlabelled Distractor 2: municipal_property_tax_receipts_2026.xlsx (smooth quarterly AR(1) progression)
    wb_t = openpyxl.Workbook()
    wst = wb_t.active
    wst.title = "Property_Tax_2026"
    wst.append(["quarter", "district_id", "grundsteuer_a_eur_k", "grundsteuer_b_eur_k", "municipal_fee_eur_k"])
    for d in C.DISTRICTS:
        ga = float(rng.uniform(420, 1250))
        gb = float(rng.uniform(1800, 6800))
        mf = float(rng.uniform(310, 1100))
        for q in ("2026-Q1", "2026-Q2", "2026-Q3", "2026-Q4"):
            ga *= float(rng.uniform(0.96, 1.04))
            gb *= float(rng.uniform(0.97, 1.03))
            mf *= float(rng.uniform(0.96, 1.04))
            wst.append([q, d, round(ga, 1), round(gb, 1), round(mf, 1)])
    _style_sheet(wst, [12, 14, 22, 22, 22])
    wb_t.save(os.path.join(target_dir, FILES["dist_tax"]))
    counts["dist_tax"] = 28

    return counts
