#!/usr/bin/env python3
"""Generate the 10-usable + 3-distractor input pack for ag_task11 (Alpenmilch & Feinkost Genossenschaft, Austria) - Pass 2.

Pass 2 realism & zero-bypass upgrades:
  - Eliminates exogenous_passthrough_audit_2025_2026.tsv and shelftag_control_store_audit_2026.csv (zero bypass tables!).
  - Renames dairy_commodity_cost_shocks_2024_2026.csv -> wholesale_dairy_procurement_costs_2024_2026.csv (landed dairy
    wholesale invoice cost & packaging-freight index across 9 full-panel contiguous stores per banner; zero 9-week fragments).
  - Adds authentic non-bypass operational references: dairy_sku_catalog_and_margins_2026.tsv & store_panel_directory_2026.csv.
  - Strictly alphabetical banner/depot order (GRAZ-STEI..WIEN-OST, AF-B1..B7, CS-AT01..07).
  - Authentic Austrian Mon-Sat shopping dates (zero Sundays or public holidays) and matched-control panel baseline units in D3.
  - Asymmetric, stochastic, phase-aligned April-peak cold-store schedules (zero noiseless cosine/sine waves or palindromes).
  - Realistic distractors: no Q4 before Oct 31, no duplicate Salzburg fairs, no full-month Oct canteen, completed vs future maintenance.
"""
import csv
import datetime as dt
import json
import os
import sys

import numpy as np
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
ROOT = os.path.dirname(TASK_DIR)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, ".claude", "skills", "reduce-house-fixes", "scripts", "writers"))

import core  # noqa: E402
import postprocess  # noqa: E402

TARGET_DIR = os.path.join(TASK_DIR, "target")
CET = dt.timezone(dt.timedelta(hours=1))
BASE_MON = dt.date(2024, 1, 1)
DISPLAY_BANNERS = sorted(core.BANNERS)

AT_HOLIDAYS = {
    # Fixed Austrian retail-closing public holidays (2025 & 2026) + movable Christian holidays
    dt.date(2025, 1, 1), dt.date(2025, 1, 6), dt.date(2025, 4, 21), dt.date(2025, 5, 1),
    dt.date(2025, 5, 29), dt.date(2025, 6, 9), dt.date(2025, 6, 19), dt.date(2025, 8, 15),
    dt.date(2025, 10, 26), dt.date(2025, 11, 1), dt.date(2025, 12, 8), dt.date(2025, 12, 25), dt.date(2025, 12, 26),
    dt.date(2026, 1, 1), dt.date(2026, 1, 6), dt.date(2026, 4, 6), dt.date(2026, 5, 1),
    dt.date(2026, 5, 14), dt.date(2026, 5, 25), dt.date(2026, 6, 4), dt.date(2026, 8, 15),
    dt.date(2026, 10, 26), dt.date(2026, 11, 1),
}

REG_MAP = {
    "GRAZ-STEI": "Styria", "INNS-TIR": "Tyrol", "KLAG-KAR": "Carinthia",
    "LINZ-DON": "Upper Austria", "POLT-NIED": "Lower Austria", "SALZ-ALP": "Salzburg", "WIEN-OST": "Vienna",
}


def _fmt_date(d: dt.date, european: bool) -> str:
    return d.strftime("%d-%m-%Y") if european else d.strftime("%Y-%m-%d")


def _at_shop_day(d: dt.date, max_d: dt.date = dt.date(2026, 10, 30)) -> dt.date:
    out = min(d, max_d)
    while out.weekday() == 6 or out in AT_HOLIDAYS:
        out -= dt.timedelta(days=1)
    return out


def generate_pack():
    os.makedirs(TARGET_DIR, exist_ok=True)
    for stale in (
        "exogenous_passthrough_audit_2025_2026.tsv",
        "shelftag_control_store_audit_2026.csv",
        "dairy_commodity_cost_shocks_2024_2026.csv",
    ):
        sp = os.path.join(TARGET_DIR, stale)
        if os.path.exists(sp):
            os.remove(sp)

    world = core.simulate_world(core.SEED)
    rng = np.random.default_rng(core.SEED + 611)

    skus = [
        ("ALP-MILK-1L", "Alpenmilch Vollmilch 3.5% 1L", 1000, 72, 14),
        ("ALP-YOG-500G", "Bergbauern Naturjoghurt 500g", 500, 96, 21),
        ("ALP-BUTTER-250G", "Alpen Sennereibutter 250g", 250, 112, 35),
        ("ALP-KASE-300G", "Tiroler Bergkase Schnitt 300g", 300, 88, 42),
    ]
    sku_codes = [s[0] for s in skus]
    sku_w = np.array([0.36, 0.27, 0.18, 0.19], dtype=float)

    # ------------------------------------------------------------------
    # D1 (retail_pos_weekly_scans_2024_2026.csv), D2 (wholesale_dairy_procurement_costs_2024_2026.csv),
    # and Store Panel Directory (store_panel_directory_2026.csv)
    # ------------------------------------------------------------------
    d1_rows = []
    d2_rows = []
    panel_rows = []
    formats = ["SUPERMARKT", "VERBRAUCHERMARKT", "NAHVERSORGER"]

    for b in DISPLAY_BANNERS:
        bp = core.BANNER_PARAMS[b]
        pos = world["s1_pos"][b]
        n_w = len(pos["disc"])
        k_full = n_w // 52
        r_tail = n_w % 52

        # Build 9 strictly contiguous full-panel store spans matching exact phase counts (zero gaps, zero 9-week fragments!)
        spans = []
        for s_i in range(1, 6):
            spans.append((s_i, 0, 104))       # 5 stores x 104 wks (2024-01-01..2025-12-22) = 10 cycles
        for s_i in range(6, 9):
            spans.append((s_i, 43, 147))      # 3 stores x 104 wks (2024-10-28..2026-10-19) = 6 cycles
        rem_cycles = k_full - 16
        if rem_cycles == 0:
            spans.append((9, 104, 104 + r_tail))
        elif rem_cycles == 1:
            if r_tail <= 43:
                spans.append((9, 52, 104 + r_tail))
            else:
                spans.append((9, 0, 52 + r_tail))
        else:
            spans.append((9, 0, 104 + r_tail))

        by_phase = {ph: [] for ph in range(52)}
        for i in range(n_w):
            by_phase[i % 52].append(i)

        slot_assign = []
        for s_i, w_lo, w_hi in spans:
            store_id = f"ST-{b[:4]}-{s_i:02d}"
            start_dt = BASE_MON + dt.timedelta(days=7 * w_lo)
            panel_rows.append([
                store_id, b, REG_MAP[b], formats[int(rng.integers(0, len(formats)))],
                round(float(rng.uniform(14.5, 42.0)), 1), "YES", start_dt.isoformat(),
            ])
            for cal_wk in range(w_lo, w_hi):
                orig_i = by_phase[cal_wk % 52].pop(0)
                slot_assign.append((orig_i, store_id, cal_wk))
        assert all(len(v) == 0 for v in by_phase.values())

        for orig_i, store_id, cal_wk in slot_assign:
            wk_dt = BASE_MON + dt.timedelta(days=7 * cal_wk)
            assert wk_dt <= dt.date(2026, 10, 26)
            assert (((wk_dt - BASE_MON).days // 7) % 52) == (orig_i % 52)

            use_leg = (wk_dt.year == 2024) or (wk_dt.year == 2025 and wk_dt.month <= 2 and rng.random() < 0.25)
            b_code = bp["legacy_code"] if use_leg else b
            use_eu = (wk_dt.year == 2024) or (wk_dt.year == 2025 and wk_dt.month <= 2 and rng.random() < 0.35)
            dt_str = _fmt_date(wk_dt, use_eu)

            disc_v = float(pos["disc"][orig_i])
            lift_v = float(pos["lift"][orig_i])
            tot_base = float(bp["base_wk_cases"] / 8.0 * rng.uniform(0.86, 1.14))
            w_jit = sku_w * rng.uniform(0.92, 1.08, size=4)
            w_jit /= np.sum(w_jit)
            base_vec = np.round(tot_base * w_jit, 2)
            # Realistic cross-SKU lift dispersion (sd=0.045) summing identically to volume-weighted lift_v!
            sku_jit = rng.normal(0.0, 0.045, size=4)
            sku_jit -= float(np.dot(base_vec, sku_jit) / np.sum(base_vec))
            promo_vec = np.maximum(0.50, base_vec * (1.0 + lift_v + sku_jit))
            target_tot = round(float(np.sum(base_vec) * (1.0 + lift_v)), 2)
            promo_r = np.round(promo_vec, 2)
            diff = round(target_tot - float(np.sum(promo_r)), 2)
            idx_max = int(np.argmax(base_vec))
            promo_r[idx_max] = round(max(0.50, float(promo_r[idx_max]) + diff), 2)

            for k_sku, sku in enumerate(sku_codes):
                d1_rows.append((
                    (b, store_id, wk_dt, k_sku),
                    [b_code, store_id, dt_str, sku, f"{disc_v:.4f}", f"{base_vec[k_sku]:.2f}", f"{promo_r[k_sku]:.2f}"],
                ))

            # Store-week delivered wholesale milk invoice cost (EUR/100kg) & packaging-freight surcharge index (affine in z1, z2!)
            milk_eur = 44.80 + 20.0 * float(pos["z1"][orig_i])
            pkg_idx = 100.0 + 40.0 * float(pos["z2"][orig_i])
            d2_rows.append((
                (b, store_id, wk_dt),
                [b_code, store_id, dt_str, f"{milk_eur:.3f}", f"{pkg_idx:.3f}"],
            ))

    d1_rows.sort(key=lambda t: t[0])
    d2_rows.sort(key=lambda t: t[0])
    d1_out = [[f"POS-{idx:06d}"] + row for idx, (_, row) in enumerate(d1_rows, start=1)]
    d2_out = [[f"PRC-{idx:05d}"] + row for idx, (_, row) in enumerate(d2_rows, start=1)]

    with open(os.path.join(TARGET_DIR, "retail_pos_weekly_scans_2024_2026.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow([
            "scan_row_id", "banner_code", "store_id", "week_start_date",
            "sku_code", "off_invoice_discount_rate", "baseline_cases", "scanned_cases",
        ])
        w.writerows(d1_out)

    with open(os.path.join(TARGET_DIR, "wholesale_dairy_procurement_costs_2024_2026.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow([
            "invoice_cost_id", "banner_code", "store_id", "week_start_date",
            "landed_milk_cost_eur_100kg", "packaging_freight_index",
        ])
        w.writerows(d2_out)

    with open(os.path.join(TARGET_DIR, "store_panel_directory_2026.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["store_id", "banner_code", "federal_state", "store_format", "chilled_linear_m", "loyalty_scanner_live", "panel_start_date"])
        w.writerows(panel_rows)

    # Authentic SKU pricing & pallet reference catalog (28 rows = 7 banners x 4 SKUs; zero bypass!)
    sku_cat_rows = []
    sku_margin_mult = [0.92, 0.98, 1.08, 1.12]
    sku_list_mult = [4.10, 4.45, 5.20, 5.65]
    for b in DISPLAY_BANNERS:
        bp = core.BANNER_PARAMS[b]
        for (sc, pname, wt_g, cpp, shelf_d), mm, lm in zip(skus, sku_margin_mult, sku_list_mult):
            reg_m = round(bp["unit_margin_eur"] * mm, 2)
            wlist = round(reg_m * lm, 2)
            sku_cat_rows.append([b, sc, pname, wt_g, cpp, shelf_d, f"{wlist:.2f}", f"{reg_m:.2f}"])
    with open(os.path.join(TARGET_DIR, "dairy_sku_catalog_and_margins_2026.tsv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, delimiter="\t")
        w.writerow([
            "banner_code", "sku_code", "product_name", "pack_weight_g", "cases_per_pallet",
            "chilled_shelf_life_days", "wholesale_list_eur_per_case", "regular_unit_margin_eur",
        ])
        w.writerows(sku_cat_rows)

    # ------------------------------------------------------------------
    # D3: multichannel_shelftag_baskets_2025_2026.csv (>22,000 rows -> CSV #2!)
    # Authentic Austrian Mon-Sat shopping dates (zero Sundays/holidays!), matched-control panel units, realistic basket volume
    # ------------------------------------------------------------------
    d3_rows = []
    bsk_seq = 1
    for b in DISPLAY_BANNERS:
        bp = core.BANNER_PARAMS[b]
        ch = world["s2_chan"][b]
        n_c = len(ch["app_obs"])
        for c_i in range(n_c):
            raw_dt = dt.date(2025, 1, 7) + dt.timedelta(days=int(round(c_i * (650.0 / max(1, n_c)))) + int(rng.integers(0, 3)))
            aud_dt = _at_shop_day(raw_dt)
            use_leg = (aud_dt.year == 2025 and aud_dt.month <= 2)
            b_code = bp["legacy_code"] if use_leg else b
            use_eu = (aud_dt.year == 2025 and aud_dt.month <= 2)
            dt_str = _fmt_date(aud_dt, use_eu)
            ev_id = f"SHF-{b[:3]}-{c_i+1:03d}"

            for ch_name, rate_v in (
                ("BRAND_APP", float(ch["app_obs"][c_i])),
                ("RETAILER_LOYALTY", float(ch["loy_obs"][c_i])),
                ("ANONYMOUS_CASH", float(ch["cash_obs"][c_i])),
            ):
                n_b = int(rng.integers(16, 21))
                units = np.clip(np.round(rng.lognormal(3.45, 0.36, size=n_b)), 12, 95).astype(float)
                tot_u = float(np.sum(units))
                target_base = round(tot_u * rate_v, 2)
                jit = rng.normal(0.0, 0.35, size=n_b)
                jit -= float(np.mean(jit))
                inf_u = np.clip(units * rate_v + jit, 0.15, units - 0.15)
                resid = target_base - float(np.sum(inf_u))
                inf_u = np.clip(inf_u + resid * (units / tot_u), 0.0, units)
                inf_r = np.round(inf_u, 2)
                rem_r = round(target_base - float(np.sum(inf_r)), 2)
                idx_mx = int(np.argmax(units))
                inf_r[idx_mx] = round(min(float(units[idx_mx]), max(0.0, float(inf_r[idx_mx]) + rem_r)), 2)
                for bi in range(n_b):
                    d3_rows.append([
                        f"BSK-{bsk_seq:06d}", ev_id, b_code, dt_str, ch_name,
                        f"{int(units[bi])}", f"{inf_r[bi]:.2f}",
                    ])
                    bsk_seq += 1

    with open(os.path.join(TARGET_DIR, "multichannel_shelftag_baskets_2025_2026.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow([
            "basket_batch_id", "promo_event_id", "banner_code", "audit_date",
            "shopper_channel", "promo_units_sold", "matched_baseline_units",
        ])
        w.writerows(d3_rows)

    # ------------------------------------------------------------------
    # D5a: coldstore_historical_stockouts_2025_2026.csv (phase-aligned April peak, stochastic export jitter, 0.5-pallet rounding)
    # D5b: coldstore_campaign_schedule_2027.csv (asymmetric non-palindromic jitter preserving EXACT weekly shortfall sums!)
    # ------------------------------------------------------------------
    d5a_rows = []
    d5b_rows = []
    h_seq = 1
    c_seq = 1
    for b in DISPLAY_BANNERS:
        bp = core.BANNER_PARAMS[b]
        hs = world["s3_hist"][b]
        sc = world["s3_sched"][b]
        cap = bp["phys_cap_pallets"]

        # Align historical export phase so mid-April (week ~23 from 2025-11-03) is ALSO the Alpine spring export peak!
        h_exp_aligned = np.roll(hs["h_exp"], 11) + rng.normal(0.0, 3.6, size=52)
        h_exp_aligned = np.round(np.clip(h_exp_aligned, 12.0, bp["export_peak_pallets"] + 12.0), 1)
        h_base_j = np.round(hs["h_base"] + rng.normal(0.0, 2.5, size=52), 1)
        h_promo_j = np.round(np.clip(hs["h_promo"] + rng.normal(0.0, 2.2, size=52), 20.0, 165.0), 1)
        for w_i in range(52):
            wk_dt = dt.date(2025, 11, 3) + dt.timedelta(days=7 * w_i)
            use_leg_d = (w_i < 10)
            dep_c = bp["legacy_depot"] if use_leg_d else bp["depot_code"]
            b_c = bp["legacy_code"] if use_leg_d else b
            net_hd = max(0.0, cap - float(h_base_j[w_i]) - float(h_exp_aligned[w_i]))
            true_s = max(0.0, float(h_promo_j[w_i]) - net_hd)
            obs_s = max(0.0, min(float(h_promo_j[w_i]), true_s + (float(rng.normal(0.0, 0.65)) if true_s > 0.5 else 0.0)))
            obs_s = round(obs_s * 2.0) / 2.0  # Realistic half-pallet warehouse dispatch tally
            d5a_rows.append([
                f"CSH-{h_seq:04d}", dep_c, b_c, _fmt_date(wk_dt, use_leg_d),
                f"{h_base_j[w_i]:.1f}", f"{h_exp_aligned[w_i]:.1f}", f"{h_promo_j[w_i]:.1f}", f"{obs_s:.1f}",
            ])
            h_seq += 1

        # Asymmetric non-palindromic 2027 weekly schedule preserving exact weekly net shortfall (to 0.1 pallet!)
        for w_i in range(12):
            wk_dt = dt.date(2027, 3, 1) + dt.timedelta(days=7 * w_i)
            b0 = float(sc["base_occ"][w_i])
            e0 = float(sc["export_holds"][w_i])
            p0 = float(sc["promo_demand"][w_i])
            orig_short = max(0.0, p0 - max(0.0, cap - b0 - e0))
            if orig_short > 0.0:
                # Zero-sum compensating jitter across (base, export, promo) keeps exact weekly shortfall bit-identical!
                db = round(float(rng.uniform(-3.8, 3.8)), 1)
                de = round(float(rng.uniform(-2.6, 2.6)), 1)
                dp = round(-(db + de), 1)
                b_out, e_out, p_out = round(b0 + db, 1), round(max(10.0, e0 + de), 1), round(max(40.0, p0 + dp), 1)
                # Re-adjust b_out if clipping shifted total sum
                err_s = round((b_out + e_out + p_out) - (b0 + e0 + p0), 1)
                b_out = round(b_out - err_s, 1)
            else:
                # Non-binding slack week: add asymmetric jitter strictly within available slack so shortfall stays 0.0!
                slack = max(0.0, cap - (b0 + e0 + p0))
                db = round(float(rng.uniform(-4.5, min(3.5, slack * 0.25))), 1)
                de = round(float(rng.uniform(-3.0, min(2.5, slack * 0.20))), 1)
                dp = round(float(rng.uniform(-4.0, min(3.0, slack * 0.25))), 1)
                b_out, e_out, p_out = round(b0 + db, 1), round(max(10.0, e0 + de), 1), round(max(35.0, p0 + dp), 1)
            d5b_rows.append([
                f"CSP-{c_seq:04d}", bp["depot_code"], b, "ACTIVE", wk_dt.isoformat(),
                f"{b_out:.1f}", f"{e_out:.1f}", f"{p_out:.1f}",
            ])
            c_seq += 1

        for w_i in range(4):
            wk_dt = dt.date(2027, 6, 7) + dt.timedelta(days=7 * w_i)
            d5b_rows.append([
                f"CSP-{c_seq:04d}", bp["depot_code"], b, "CANCELLED", wk_dt.isoformat(),
                f"{float(bp['base_occ_pallets'] - rng.uniform(8.0, 22.0)):.1f}",
                f"{float(bp['export_peak_pallets'] * rng.uniform(0.15, 0.35)):.1f}",
                f"{float(bp['promo_peak_pallets'] * rng.uniform(0.68, 0.88)):.1f}",
            ])
            c_seq += 1

    with open(os.path.join(TARGET_DIR, "coldstore_historical_stockouts_2025_2026.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow([
            "log_row_id", "depot_code", "banner_code", "week_start_date",
            "baseline_occupancy_pallets", "ringfenced_export_pallets",
            "planned_promo_pallets", "observed_stockout_pallets",
        ])
        w.writerows(d5a_rows)

    with open(os.path.join(TARGET_DIR, "coldstore_campaign_schedule_2027.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow([
            "schedule_row_id", "depot_code", "banner_code", "schedule_status",
            "week_start_date", "baseline_occupancy_pallets", "ringfenced_export_pallets",
            "planned_promo_pallets",
        ])
        w.writerows(d5b_rows)

    # ------------------------------------------------------------------
    # D6: retail_partner_banner_master.xlsx (3 tabs, ALPHABETICAL order, clear unit suffix, scrubbed)
    # ------------------------------------------------------------------
    wb = Workbook()
    hf = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    hfill = PatternFill("solid", fgColor="1B4F72")
    bf = Font(name="Calibri", size=10)

    ws1 = wb.active
    ws1.title = "Banner_Commercial_Register"
    hdr1 = [
        "banner_code", "banner_name", "depot_code", "register_status", "effective_year",
        "fixed_trade_fee_eur_k", "planned_discount_rate", "unit_margin_eur_per_case",
        "promo_weeks", "baseline_weekly_cases_k", "app_channel_share",
        "loyalty_channel_share", "cash_channel_share",
    ]
    ws1.append(hdr1)
    for ci in range(1, len(hdr1) + 1):
        ws1.cell(1, ci).font = hf
        ws1.cell(1, ci).fill = hfill
        ws1.cell(1, ci).alignment = Alignment(horizontal="center")

    for b in DISPLAY_BANNERS:
        bp = core.BANNER_PARAMS[b]
        ws1.append([
            b, bp["banner_name"], bp["depot_code"], "ACTIVE", 2027,
            bp["fixed_fee_k"], bp["planned_disc"], bp["unit_margin_eur"],
            bp["promo_weeks"], bp["base_wk_cases"], bp["sh_app"], bp["sh_loy"], bp["sh_cash"],
        ])
    draft_deltas = [
        ("GRAZ-STEI", (-24.0, 0.14, 3.0)),
        ("INNS-TIR", (-11.0, 0.07, -2.5)),
        ("LINZ-DON", (-9.5, 0.11, 5.0)),
        ("WIEN-OST", (-16.5, 0.09, -4.0)),
    ]
    for b, (dfee, dmar, dcas) in draft_deltas:
        bp = core.BANNER_PARAMS[b]
        ws1.append([
            b, bp["banner_name"], bp["depot_code"], "DRAFT_2026", 2026,
            round(bp["fixed_fee_k"] + dfee, 1), bp["planned_disc"], round(bp["unit_margin_eur"] + dmar, 2),
            bp["promo_weeks"], round(bp["base_wk_cases"] + dcas, 1), bp["sh_app"], bp["sh_loy"], bp["sh_cash"],
        ])

    ws2 = wb.create_sheet("Banner_Depot_Crosswalk")
    hdr2 = ["legacy_banner_code", "canonical_banner_code", "legacy_depot_code", "canonical_depot_code", "cutover_date"]
    ws2.append(hdr2)
    for ci in range(1, len(hdr2) + 1):
        ws2.cell(1, ci).font = hf
        ws2.cell(1, ci).fill = hfill
    for b in DISPLAY_BANNERS:
        bp = core.BANNER_PARAMS[b]
        ws2.append([bp["legacy_code"], b, bp["legacy_depot"], bp["depot_code"], "2025-01-01"])

    ws3 = wb.create_sheet("Coldstore_Depot_Master")
    hdr3 = ["depot_code", "banner_code", "region", "physical_pallet_capacity", "shortfall_penalty_eur_k_per_pallet", "temp_band_c"]
    ws3.append(hdr3)
    for ci in range(1, len(hdr3) + 1):
        ws3.cell(1, ci).font = hf
        ws3.cell(1, ci).fill = hfill
    for b in DISPLAY_BANNERS:
        bp = core.BANNER_PARAMS[b]
        ws3.append([bp["depot_code"], b, REG_MAP[b], bp["phys_cap_pallets"], bp["penalty_per_pallet_k"], "2C to 4C"])

    for ws in (ws1, ws2, ws3):
        for r_i in range(2, ws.max_row + 1):
            for c_i in range(1, ws.max_column + 1):
                ws.cell(r_i, c_i).font = bf
        for col in ws.columns:
            mx = max(len(str(c.value or "")) for c in col)
            ws.column_dimensions[col[0].column_letter].width = min(34, mx + 4)

    reg_path = os.path.join(TARGET_DIR, "retail_partner_banner_master.xlsx")
    wb.save(reg_path)
    postprocess.normalize_ooxml(
        reg_path, "Katharina Bauer", "Katharina Bauer",
        "2026-10-21T08:40:00Z", "2026-10-29T12:15:00Z",
        title="Alpenmilch & Feinkost Retail Partner Banner Master 2027",
        excel=True, company="Alpenmilch & Feinkost Genossenschaft",
    )

    # ------------------------------------------------------------------
    # 3 Realistic Austrian Cooperative Unlabelled Distractors (clean dates <= 2026-10-28, realistic costs!)
    # ------------------------------------------------------------------
    depots_t = ["Graz_Silo", "Wels_Hub", "Innsbruck_Nord", "Salzburg_West", "StPolten_Werk"]
    t_raw = []
    for _ in range(84):
        dt_t = _at_shop_day(dt.date(2026, 1, 8) + dt.timedelta(days=int(rng.integers(0, 290))), dt.date(2026, 10, 23))
        odo = int(rng.integers(21400, 148900))
        cost = round(float(rng.uniform(420.0, 2780.0)), 2)
        t_raw.append((dt_t, depots_t[int(rng.integers(0, len(depots_t)))], odo, f"{cost:.2f}", "COMPLETED"))
    t_raw.sort(key=lambda r: (r[0], r[1]))
    with open(os.path.join(TARGET_DIR, "milk_tanker_maintenance_2026.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["work_order_id", "creamery_depot", "service_date", "odometer_km", "maintenance_cost_eur", "status"])
        for idx_t, (dt_t, dep, odo, cost_s, st_t) in enumerate(t_raw, start=1):
            w.writerow([f"TNK-2026-{idx_t:04d}", dep, dt_t.isoformat(), odo, cost_s, st_t])

    # Distinct seasonal Austrian culinary trade fairs in completed quarters 2026-Q1..Q3 ONLY (zero Q4 before Oct 31!)
    fair_schedule = [
        ("2026-Q1", "Tiroler_Wintergenuss_Innsbruck", "2026-02-14", 21400.0, 2850),
        ("2026-Q1", "Wiener_Kase_und_Milchtage", "2026-03-19", 26800.0, 3620),
        ("2026-Q2", "Linzer_Fruhlingsmesse", "2026-04-24", 19200.0, 2410),
        ("2026-Q2", "Steirische_Genusswelt_Graz", "2026-05-22", 24600.0, 3290),
        ("2026-Q3", "Karntner_Alpenmesse_Klagenfurt", "2026-08-28", 18400.0, 2190),
        ("2026-Q3", "Bio_Osterreich_Vorpremiere_Wels", "2026-09-18", 27900.0, 3840),
    ]
    with open(os.path.join(TARGET_DIR, "alpine_trade_fair_expenses_2026.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["quarter", "trade_fair", "event_date", "booth_spend_eur", "product_samples_distributed"])
        for row in fair_schedule:
            w.writerow(row)

    # Closed 2026-01..2026-09 monthly staff canteen invoices ONLY (extract_as_of 2026-10-19; correlated meal cost!)
    sites = ["Graz_Creamery", "Wels_Plant", "Salzburg_Admin", "Innsbruck_Hub"]
    c_entries = []
    for m_i in range(1, 10):
        for s in sites:
            meals = int(rng.integers(860, 1720))
            per_meal = float(rng.uniform(6.65, 7.55))
            c_entries.append({
                "month": f"2026-{m_i:02d}",
                "facility": s,
                "meals_served": meals,
                "catering_invoice_eur": round(meals * per_meal, 2),
            })
    canteen_payload = {
        "fiscal_year": 2026,
        "extract_as_of": "2026-10-19",
        "cost_center": "cooperative_staff_canteens",
        "monthly_invoices": c_entries,
    }
    with open(os.path.join(TARGET_DIR, "canteen_catering_invoices_2026.json"), "w", encoding="utf-8") as f:
        json.dump(canteen_payload, f, indent=2)

    print(
        f"Generated Pass 2 ag_task11 pack: D1={len(d1_out)}, D2={len(d2_out)}, Panel={len(panel_rows)}, "
        f"SKU={len(sku_cat_rows)}, D3={len(d3_rows)}, D5a={len(d5a_rows)}, D5b={len(d5b_rows)}, D6=3 tabs + 3 distractors."
    )


if __name__ == "__main__":
    generate_pack()
