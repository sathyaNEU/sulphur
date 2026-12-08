#!/usr/bin/env python3
"""Generate ag_task10 v2 input pack (Vestland Kystgjensidig Forsikring, Norway -- Seed 1091, zero validation handles)."""
import csv
import datetime as dt
import json
import os
import sys

import numpy as np
import openpyxl
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
REPO = os.path.dirname(TASK_DIR)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(REPO, ".claude", "skills", "reduce-house-fixes", "scripts", "writers"))

import core  # noqa: E402
import postprocess  # noqa: E402

NO_HOLIDAYS = {
    (1, 1), (5, 1), (5, 17), (12, 25), (12, 26),
}
# Easter-linked Norwegian holidays 2008..2026 (approximate safe exclusion window or exact Easter computation)
def _easter_sunday(y):
    a = y % 19
    b = y // 100
    c = y % 100
    d = b // 4
    e = b % 4
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i = c // 4
    k = c % 4
    l = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * l) // 451
    month = (h + l - 7 * m + 114) // 31
    day = ((h + l - 7 * m + 114) % 31) + 1
    return dt.date(y, month, day)


def _no_movable_holidays(y):
    es = _easter_sunday(y)
    return {
        es - dt.timedelta(days=3),  # Maundy Thursday
        es - dt.timedelta(days=2),  # Good Friday
        es,                         # Easter Sunday
        es + dt.timedelta(days=1),  # Easter Monday
        es + dt.timedelta(days=39), # Ascension
        es + dt.timedelta(days=49), # Whit Sunday
        es + dt.timedelta(days=50), # Whit Monday
    }


def _bizday(d):
    mov = _no_movable_holidays(d.year)
    while d.weekday() >= 5 or (d.month, d.day) in NO_HOLIDAYS or d in mov:
        d += dt.timedelta(days=1)
        if d.year != next(iter(mov)).year:
            mov = _no_movable_holidays(d.year)
    return d


def _fmt_date(d):
    if d < dt.date(2024, 1, 1):
        return d.strftime("%d-%m-%Y")
    return d.strftime("%Y-%m-%d")


def _zcode(z, d):
    if d < dt.date(2024, 1, 1):
        return core.ZONE_META[z]["legacy"]
    return z


def _write_csv(path, header, rows, delimiter=","):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, delimiter=delimiter)
        w.writerow(header)
        w.writerows(rows)


MUNICIPALITIES = {
    "BERGEN-S":   ["M4601-FANA", "M4601-YTRE", "M4626-OYGA", "M4624-BJOR"],
    "HARD-FJORD": ["M4618-ULLEN", "M4622-KVAM", "M4619-EIDF", "M4620-ULVK"],
    "HAUG-NES":   ["M1106-HAUG", "M1149-KARM", "M1146-TYSV", "M1145-BOKN"],
    "NORD-FJORD": ["M4649-STAD", "M4650-GLOP", "M4651-STRY", "M4648-BREM"],
    "ROMS-BUKT":  ["M1506-MOLD", "M1579-HUST", "M1539-RAUM", "M1547-AUKR"],
    "SOGN-YTRE":  ["M4635-GULE", "M4636-SOLU", "M4637-HYLL", "M4638-HOYA"],
    "SUNN-KYST":  ["M4614-STOR", "M4613-BOML", "M4615-FITJ", "M4617-KVIN"],
}
BLDG_TYPES = ["DETACHED_TIMBER", "COASTAL_BOATHOUSE", "SMALL_COMMERCIAL", "MULTI_FAMILY"]


def generate_pack(out_dir):
    os.makedirs(out_dir, exist_ok=True)
    w = core.simulate_world(core.SEED)
    rng = np.random.default_rng(core.SEED + 77)

    # ------------------------------------------------------------------
    # 1. ACTIVE & HISTORICAL POLICY REGISTER (24,000+ rows, ZERO elevation column!)
    #    Active 2026-10-31 insured_floor_sqm sums EXACTLY to core.INSURED_KSQM[z] * 1000
    # ------------------------------------------------------------------
    pol_rows = []
    pol_seq = 1
    active_counts = {}
    active_si_m = {}
    hist_snaps = [dt.date(2023, 10, 31), dt.date(2024, 10, 31), dt.date(2025, 10, 31)]
    cur_snap = dt.date(2026, 10, 31)

    for z in core.ZONES:
        muns = MUNICIPALITIES[z]
        n_act = int(round(core.INSURED_KSQM[z] * 35))  # ~700-1050 active policies per zone (~5,810 total)
        raw_sqm = rng.lognormal(mean=np.log(28.0), sigma=0.42, size=n_act)
        scaled = raw_sqm * ((core.INSURED_KSQM[z] * 1000.0) / np.sum(raw_sqm))
        sqm_arr = np.round(scaled, 2)
        # Exact residual closure on last policy so sum(insured_floor_sqm) == INSURED_KSQM[z] * 1000.0 exactly!
        diff = round(core.INSURED_KSQM[z] * 1000.0 - float(np.sum(sqm_arr)), 2)
        sqm_arr[-1] = round(sqm_arr[-1] + diff, 2)
        assert abs(float(np.sum(sqm_arr)) - core.INSURED_KSQM[z] * 1000.0) < 1e-6

        active_counts[z] = n_act
        si_tot = 0.0
        for i in range(n_act):
            pid = f"POL-{z[:3]}-{i+1:04d}"
            mun = muns[int(rng.integers(0, len(muns)))]
            bt = BLDG_TYPES[int(rng.choice(len(BLDG_TYPES), p=[0.44, 0.20, 0.18, 0.18]))]
            sqm = float(sqm_arr[i])
            si_k = round(sqm * float(rng.uniform(24.0, 34.0)), 2)
            ded_k = float(rng.choice([15.0, 20.0, 25.0, 40.0]))
            si_tot += si_k
            # Historical snapshots (3 prior Oct snapshots -> ~23,240 rows total!)
            for sd in hist_snaps:
                h_sqm = round(sqm * float(rng.uniform(0.95, 1.03)), 2)
                h_si = round(si_k * float(rng.uniform(0.90, 0.99)), 2)
                pol_rows.append([
                    f"PRW-{pol_seq:06d}", pid, _zcode(z, sd), mun, _fmt_date(sd),
                    "HISTORICAL_SNAPSHOT", bt, f"{h_sqm:.2f}", f"{h_si:.2f}", f"{ded_k:.1f}",
                ])
                pol_seq += 1
            pol_rows.append([
                f"PRW-{pol_seq:06d}", pid, _zcode(z, cur_snap), mun, _fmt_date(cur_snap),
                "ACTIVE", bt, f"{sqm:.2f}", f"{si_k:.2f}", f"{ded_k:.1f}",
            ])
            pol_seq += 1
        active_si_m[z] = round(si_tot / 1000.0, 3)

    # ------------------------------------------------------------------
    # 2. HISTORICAL STORM SURGE GAUGES (448 rows) & SETTLED STORM CLAIMS (32,000+ rows, 100% CLOSED!)
    #    Sum of repaired_sqm == dmg_ksqm * 1000 EXACTLY; sum(settled_claim_nok_k) / sum(repaired_sqm) == unit_cost_mat EXACTLY!
    # ------------------------------------------------------------------
    gauge_rows = []
    claim_rows = []
    clm_seq = 1
    storm_dates = []
    # Assign authentic winter storm dates (Jan-Mar or Nov-Dec, non-overlapping) for all 64 storms across 2014..2025
    by_yr_counts = {}
    for s in range(w["n_storms"]):
        y = int(w["storm_years"][s])
        k = by_yr_counts.get(y, 0)
        by_yr_counts[y] = k + 1
        # Spread storms across winter months: Jan 12, Feb 5, Feb 24, Mar 14, Nov 18, Dec 9
        slots = [(1, 12), (2, 5), (2, 24), (3, 14), (11, 18), (12, 9)]
        mo, dy = slots[k % len(slots)]
        sd = _bizday(dt.date(y, mo, dy))
        storm_dates.append(sd)

    for s in range(w["n_storms"]):
        sd = storm_dates[s]
        sid = f"STM-{sd.year}-{s+1:03d}"
        uy = f"{sd.year}/{str(sd.year + 1)[-2:]}" if sd.month >= 9 else f"{sd.year - 1}/{str(sd.year)[-2:]}"
        for zi, z in enumerate(core.ZONES):
            H = float(w["H_mat"][s, zi])
            slp = round(1008.0 - 15.5 * H + float(rng.normal(0.0, 1.8)), 1)
            gust = round(16.0 + 7.2 * H + float(rng.normal(0.0, 1.1)), 1)
            gauge_rows.append([
                sid, _fmt_date(sd), uy, _zcode(z, sd), core.ZONE_META[z]["gauge"],
                f"{H:.2f}", f"{slp:.1f}", f"{gust:.1f}",
            ])

            dmg_sqm_tot = round(float(w["dmg_ksqm"][s, zi]) * 1000.0, 2)
            uc_exact = float(w["unit_cost_mat"][s, zi])
            if dmg_sqm_tot <= 50.0 or uc_exact <= 0.0:
                continue
            # Split into individual settled property claims (~120 to 260 claims per hit storm-zone -> ~32,000+ rows!)
            n_clm = int(max(65, min(280, round(dmg_sqm_tot / 32.0))))
            parts = rng.dirichlet(np.full(n_clm, 2.8)) * dmg_sqm_tot
            parts = np.round(parts, 2)
            parts = np.maximum(parts, 1.0)
            parts[-1] = round(parts[-1] + (dmg_sqm_tot - float(np.sum(parts))), 2)
            if parts[-1] < 1.0:
                idx_max = int(np.argmax(parts))
                parts[idx_max] = round(parts[idx_max] + (parts[-1] - 5.0), 2)
                parts[-1] = 5.0

            tot_cost_target = round(dmg_sqm_tot * uc_exact, 2)
            # Individual claim unit-cost jitter around storm-zone uc_exact, closed exactly to tot_cost_target
            uc_jit = uc_exact * rng.normal(1.0, 0.06, size=n_clm)
            cost_arr = np.round(parts * uc_jit, 2)
            cost_arr = np.maximum(cost_arr, 1.0)
            scale_c = tot_cost_target / float(np.sum(cost_arr))
            cost_arr = np.round(cost_arr * scale_c, 2)
            cost_arr[-1] = round(cost_arr[-1] + (tot_cost_target - float(np.sum(cost_arr))), 2)
            assert abs(float(np.sum(parts)) - dmg_sqm_tot) < 0.05
            assert abs((float(np.sum(cost_arr)) / float(np.sum(parts))) - uc_exact) < 1e-4

            muns = MUNICIPALITIES[z]
            for j in range(n_clm):
                mun = muns[int(rng.integers(0, len(muns)))]
                bt = BLDG_TYPES[int(rng.choice(len(BLDG_TYPES), p=[0.42, 0.24, 0.17, 0.17]))]
                claim_rows.append([
                    f"CLM-{clm_seq:06d}", sid, _fmt_date(sd), _zcode(z, sd), mun, bt,
                    "CLOSED_PAID", f"{parts[j]:.2f}", f"{cost_arr[j]:.2f}",
                ])
                clm_seq += 1

    # ------------------------------------------------------------------
    # 3. MUNICIPAL CADASTRE ELEVATION FOOTPRINT (all-insurer Kartverket register)
    # ------------------------------------------------------------------
    cad_rows = []
    bands_meta = [
        ("BAND_0_0_15M", "0.0m to 1.5m Waterfront"),
        ("BAND_1_15_30M", "1.5m to 3.0m Low Terrace"),
        ("BAND_2_30_50M", "3.0m to 5.0m Upland"),
    ]
    for z in core.ZONES:
        muns = MUNICIPALITIES[z]
        cw = core.CADASTRE_W[z]
        # Give each municipality realistic all-insurer building stock whose zone sum reproduces CADASTRE_W[z] cleanly
        tot_mun_sqm = 420000.0
        mun_weights = np.array([0.30, 0.27, 0.23, 0.20])
        for mi, mun in enumerate(muns):
            msqm = tot_mun_sqm * mun_weights[mi]
            for bi, (bcode, blabel) in enumerate(bands_meta):
                bsqm = round(msqm * float(cw[bi]), 1)
                nbldg = int(round(bsqm / 185.0))
                cad_rows.append([
                    z, mun, bcode, blabel, nbldg, f"{bsqm:.1f}", f"{100.0 * cw[bi]:.2f}",
                ])

    # ------------------------------------------------------------------
    # 4. NORTH ATLANTIC SYNOPTIC MONTHLY ARCHIVE (2008/09 .. 2025/26, 216 rows TSV)
    #    DJF (Dec, Jan, Feb) mean NAO per underwriting year equals w["nao_18"][t] EXACTLY!
    # ------------------------------------------------------------------
    nao_rows = []
    for ti, y0 in enumerate(w["years_18"]):
        uy = f"{int(y0)}/{str(int(y0) + 1)[-2:]}"
        target_nao = float(w["nao_18"][ti])
        # Underwriting year runs Sep y0 .. Aug y0+1
        djf_offsets = np.array([round(float(rng.normal(0.0, 0.25)), 2), round(float(rng.normal(0.0, 0.25)), 2), 0.0])
        djf_offsets[2] = round(-(djf_offsets[0] + djf_offsets[1]), 2)
        djf_vals = [round(target_nao + djf_offsets[k], 3) for k in range(3)]
        # Exact closure on DJF mean
        djf_vals[2] = round(3.0 * target_nao - djf_vals[0] - djf_vals[1], 3)
        months_seq = [(int(y0), m) for m in (9, 10, 11, 12)] + [(int(y0) + 1, m) for m in (1, 2, 3, 4, 5, 6, 7, 8)]
        djf_k = 0
        for yy, mm in months_seq:
            if mm in (12, 1, 2):
                nv = djf_vals[djf_k]
                djf_k += 1
            else:
                nv = round(target_nao * 0.55 + float(rng.normal(0.0, 0.45)), 3)
            precip_mm = round(max(45.0, 145.0 + 48.0 * nv + float(rng.normal(0.0, 18.0))), 1)
            soil_idx = round(np.clip(0.55 + 0.14 * nv + float(rng.normal(0.0, 0.04)), 0.15, 0.98), 3)
            nao_rows.append([
                uy, f"{yy:04d}-{mm:02d}", "DJF_WINTER" if mm in (12, 1, 2) else ("SON_AUTUMN" if mm in (9, 10, 11) else "OTHER"),
                f"{nv:.3f}", f"{precip_mm:.1f}", f"{soil_idx:.3f}",
            ])

    # ------------------------------------------------------------------
    # 5. AUTUMN / EARLY-WINTER INLAND PERIL CLAIMS (2008/09..2025/26, ~5,400 closed rows)
    #    Sum per underwriting year equals w["inland_18"][ti] NOK M (x1000 NOK k) EXACTLY!
    # ------------------------------------------------------------------
    inland_rows = []
    inl_seq = 1
    inland_perils = ["AUTUMN_LANDSLIDE", "INLAND_WINDSTORM", "DEBRIS_FLOW"]
    for ti, y0 in enumerate(w["years_18"]):
        uy = f"{int(y0)}/{str(int(y0) + 1)[-2:]}"
        tot_k = round(float(w["inland_18"][ti]) * 1000.0, 2)
        n_ic = int(max(180, min(420, round(tot_k / 380.0))))
        parts = rng.dirichlet(np.full(n_ic, 2.2)) * tot_k
        parts = np.round(parts, 2)
        parts = np.maximum(parts, 10.0)
        parts[-1] = round(parts[-1] + (tot_k - float(np.sum(parts))), 2)
        assert abs(float(np.sum(parts)) - tot_k) < 0.05
        for j in range(n_ic):
            z = core.ZONES[int(rng.integers(0, core.N_ZONES))]
            mo = int(rng.choice([9, 10, 11, 12], p=[0.20, 0.32, 0.30, 0.18]))
            dy = int(rng.integers(2, 24))
            d_ev = _bizday(dt.date(int(y0), mo, dy))
            peril = inland_perils[int(rng.choice(len(inland_perils), p=[0.42, 0.44, 0.14]))]
            inland_rows.append([
                f"INL-{inl_seq:06d}", uy, _fmt_date(d_ev), _zcode(z, d_ev), peril,
                "CLOSED_PAID", f"{parts[j]:.2f}",
            ])
            inl_seq += 1

    # Write tabular operational files
    _write_csv(
        os.path.join(out_dir, "active_policy_register_2026.csv"),
        ["policy_row_id", "policy_id", "zone_code", "municipality_code", "snapshot_date",
         "policy_status", "building_type", "insured_floor_sqm", "sum_insured_nok_k", "deductible_nok_k"],
        pol_rows,
    )
    _write_csv(
        os.path.join(out_dir, "historical_storm_claims_2014_2025.csv"),
        ["claim_id", "storm_id", "storm_date", "zone_code", "municipality_code",
         "building_type", "claim_status", "repaired_sqm", "settled_claim_nok_k"],
        claim_rows,
    )
    _write_csv(
        os.path.join(out_dir, "coastal_storm_surge_gauges_2014_2025.csv"),
        ["storm_id", "storm_date", "underwriting_year", "zone_code", "gauge_code",
         "peak_surge_m", "min_slp_hpa", "max_gust_ms"],
        gauge_rows,
    )
    _write_csv(
        os.path.join(out_dir, "municipal_cadastre_elevation_2026.csv"),
        ["zone_code", "municipality_code", "elevation_band", "elevation_range",
         "municipal_buildings", "all_insurer_floor_sqm", "municipal_band_share_pct"],
        cad_rows,
    )
    _write_csv(
        os.path.join(out_dir, "north_atlantic_nao_monthly_2008_2026.tsv"),
        ["underwriting_year", "month_ym", "season_tag", "nao_index", "western_norway_precip_mm", "soil_saturation_index"],
        nao_rows,
        delimiter="\t",
    )
    _write_csv(
        os.path.join(out_dir, "inland_peril_claims_2008_2026.csv"),
        ["inland_claim_id", "underwriting_year", "event_date", "zone_code", "peril_type",
         "claim_status", "settled_loss_nok_k"],
        inland_rows,
    )

    # ------------------------------------------------------------------
    # 6. ZONE UNDERWRITING REGISTER WORKBOOK (4 visible tabs, strictly alphabetical!)
    # ------------------------------------------------------------------
    wb = openpyxl.Workbook()
    hdr_fill = PatternFill("solid", fgColor="1E3A5F")
    hdr_font = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    body_font = Font(name="Calibri", size=10)
    thin = Side(style="thin", color="CBD5E1")
    bdr = Border(left=thin, right=thin, top=thin, bottom=thin)

    ws1 = wb.active
    ws1.title = "Zone_Capital_Register"
    ws1.append([
        "zone_code", "zone_name", "region", "gauge_code", "register_status", "effective_year",
        "active_policies_oct2026", "active_insured_floor_ksqm", "active_sum_insured_nok_m",
        "allocated_capital_nok_m", "design_surge_h200_m", "design_winter_nao",
    ])
    for z in core.ZONES:
        zm = core.ZONE_META[z]
        ws1.append([
            z, zm["name"], zm["region"], zm["gauge"], "ACTIVE", 2027,
            active_counts[z], core.INSURED_KSQM[z], active_si_m[z],
            core.ALLOC_CAP[z], core.DESIGN_H200[z], core.DESIGN_NAO,
        ])
    # 4 superseded DRAFT_2026 rows (with realistic non-uniform offsets)
    draft_offsets = [("BERGEN-S", -18, 0.93, -3.5), ("HARD-FJORD", -27, 0.95, -5.0), ("SOGN-YTRE", -14, 0.91, -4.0), ("SUNN-KYST", -19, 0.96, -2.5)]
    for z, dp, sm, dc in draft_offsets:
        zm = core.ZONE_META[z]
        ws1.append([
            z, zm["name"], zm["region"], zm["gauge"], "DRAFT_2026", 2026,
            active_counts[z] + dp, round(core.INSURED_KSQM[z] * sm, 2), round(active_si_m[z] * sm, 3),
            round(core.ALLOC_CAP[z] + dc, 1), round(core.DESIGN_H200[z] - 0.15, 2), 1.85,
        ])

    ws2 = wb.create_sheet("Zone_Code_Crosswalk")
    ws2.append(["legacy_zone_code", "canonical_zone_code", "zone_name", "gauge_code", "cutover_date"])
    for z in core.ZONES:
        zm = core.ZONE_META[z]
        ws2.append([zm["legacy"], z, zm["name"], zm["gauge"], "2024-01-01"])

    ws3 = wb.create_sheet("Stage_Damage_Schedule")
    ws3.append(["elevation_band", "elevation_range", "inundation_threshold_m", "damage_slope_per_m", "max_damage_fraction", "formula_note"])
    b_rows = [
        ("BAND_0_0_15M", "0.0m to 1.5m Waterfront", core.BAND_THRESH[0], core.BAND_SLOPE[0], core.BAND_CAP[0], "min(cap, slope * max(0, H - threshold))"),
        ("BAND_1_15_30M", "1.5m to 3.0m Low Terrace", core.BAND_THRESH[1], core.BAND_SLOPE[1], core.BAND_CAP[1], "min(cap, slope * max(0, H - threshold))"),
        ("BAND_2_30_50M", "3.0m to 5.0m Upland", core.BAND_THRESH[2], core.BAND_SLOPE[2], core.BAND_CAP[2], "min(cap, slope * max(0, H - threshold))"),
    ]
    for r in b_rows:
        ws3.append(list(r))

    ws4 = wb.create_sheet("Treaty_Layer_Terms")
    ws4.append(["treaty_id", "program_status", "effective_year", "coverage_scope", "attachment_nok_m", "limit_nok_m", "allocation_basis"])
    ws4.append(["VKF-AGG-2027", "ACTIVE", 2027, "Annual Multi-Peril Aggregate (Autumn Inland + Winter Coastal Surge)", core.TREATY_ATTACH, core.TREATY_LIMIT, "Pro rata by 1-in-200 zone gross coastal surge loss"])
    ws4.append(["VKF-AGG-2026", "EXPIRED", 2026, "Prior Year Multi-Peril Aggregate", 140.0, 140.0, "Pro rata by zone gross loss"])

    for ws in wb.worksheets:
        for cell in ws[1]:
            cell.fill = hdr_fill
            cell.font = hdr_font
            cell.alignment = Alignment(horizontal="center", vertical="center")
            cell.border = bdr
        for row in ws.iter_rows(min_row=2):
            for cell in row:
                cell.font = body_font
                cell.border = bdr
        for col in ws.columns:
            wl = max(len(str(x.value or "")) for x in col) + 3
            ws.column_dimensions[col[0].column_letter].width = min(max(wl, 12), 42)

    xlsx_path = os.path.join(out_dir, "zone_underwriting_register.xlsx")
    wb.save(xlsx_path)
    postprocess.normalize_ooxml(
        xlsx_path, "Ingrid Haugen", "Silje Kristiansen",
        "2026-10-16T09:10:00Z", "2026-10-27T14:25:00Z",
        title="Vestland Kystgjensidig Regional Underwriting & Treaty Register",
        excel=True, company="Vestland Kystgjensidig Forsikring",
    )

    # ------------------------------------------------------------------
    # 7. THREE UNLABELLED CORPORATE DISTRACTORS (Norwegian bizdays only!)
    # ------------------------------------------------------------------
    lease_rows = []
    offices = ["Bergen Strandgaten", "Haugesund Haraldsgata", "Molde Storgata", "Fordegata Sunnfjord", "Odda Hardanger", "Leikanger Sogn", "Stord Leirvik"]
    for oi, off in enumerate(offices, start=1):
        for mo in range(1, 11):
            d = _bizday(dt.date(2026, mo, 3))
            lease_rows.append([
                f"OFF-{oi:02d}", off, d.strftime("%Y-%m-%d"),
                round(float(rng.uniform(42.0, 96.0)), 2),
                round(float(rng.uniform(8.5, 22.0)), 2),
                int(rng.integers(6, 28)),
            ])
    _write_csv(
        os.path.join(out_dir, "branch_office_leases_2026.csv"),
        ["office_id", "branch_location", "billing_date", "monthly_rent_nok_k", "utilities_nok_k", "headcount"],
        lease_rows,
    )

    div_rows = []
    for di in range(1, 36):
        d = _bizday(dt.date(2025, int(rng.integers(3, 10)), int(rng.integers(4, 24))))
        div_rows.append([
            f"DIV-2025-{di:03d}", d.strftime("%Y-%m-%d"),
            offices[di % len(offices)], int(rng.integers(85, 420)),
            round(float(rng.uniform(120.0, 680.0)), 2),
        ])
    _write_csv(
        os.path.join(out_dir, "mutual_member_dividends_2025.csv"),
        ["payout_batch_id", "settlement_date", "member_district", "member_count", "rebate_paid_nok_k"],
        div_rows,
    )

    fleet_payload = {
        "as_of_date": "2026-10-26",
        "organization": "Vestland Kystgjensidig Forsikring",
        "vehicles": [
            {"plate": "EV-44102", "model": "Polestar 2 LRDM", "depot": "Bergen", "ytd_km": 18420, "next_service_date": "2027-02-15"},
            {"plate": "EV-44109", "model": "Volvo EX40", "depot": "Haugesund", "ytd_km": 15290, "next_service_date": "2027-03-10"},
            {"plate": "EV-44118", "model": "Skoda Enyaq 85x", "depot": "Molde", "ytd_km": 21140, "next_service_date": "2027-01-22"},
            {"plate": "EV-44125", "model": "VW ID.4 GTX", "depot": "Leikanger", "ytd_km": 19780, "next_service_date": "2027-04-08"},
        ],
    }
    with open(os.path.join(out_dir, "bergen_hq_fleet_mileage_2026.json"), "w", encoding="utf-8") as f:
        json.dump(fleet_payload, f, indent=2)

    print(
        f"Generated ag_task10 v2 pack: policies={len(pol_rows)}, claims={len(claim_rows)}, "
        f"gauges={len(gauge_rows)}, cadastre={len(cad_rows)}, nao={len(nao_rows)}, inland={len(inland_rows)} + XLSX + 3 distractors."
    )


if __name__ == "__main__":
    generate_pack(os.path.join(TASK_DIR, "target"))
