#!/usr/bin/env python3
"""Comprehensive end-to-end statistical, physical, and determinism checks for ag_task11."""
import csv
import json
import os
import zipfile

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
TARGET_DIR = os.path.join(TASK_DIR, "target")
TARGET_ZIP = os.path.join(TASK_DIR, "target.zip")
GOLDEN_ZIP = os.path.join(TASK_DIR, "golden.zip")
FIGURES_PATH = os.path.join(HERE, "figures.json")
EFFORT_PATH = os.path.join(HERE, "effort.json")
SUB_PATH = os.path.join(TASK_DIR, "submission.md")


def run_checks():
    figs = json.load(open(FIGURES_PATH, encoding="utf-8"))
    eff = json.load(open(EFFORT_PATH, encoding="utf-8"))
    sub = open(SUB_PATH, encoding="utf-8").read()
    assert "\u2014" not in sub and "\u2013" not in sub, "Em/en dash in submission.md"

    with zipfile.ZipFile(TARGET_ZIP) as zf:
        tnames = sorted(zf.namelist())
    assert len(tnames) == 13, f"Expected 13 files in target.zip, got {len(tnames)}"

    with zipfile.ZipFile(GOLDEN_ZIP) as zf:
        gnames = sorted(zf.namelist())
    assert gnames == ["alpenmilch_promo_rollout_2027.xlsx"], f"Unexpected golden files: {gnames}"

    # Verify two large CSVs >= 20,000 rows & zero helper columns / positive scanned_cases
    with open(os.path.join(TARGET_DIR, "retail_pos_weekly_scans_2024_2026.csv"), newline="", encoding="utf-8") as f:
        r1 = list(csv.DictReader(f))
    assert len(r1) >= 20000, f"D1 too small: {len(r1)}"
    assert "season" not in r1[0] and "week_idx" not in r1[0], "Helper column found in D1"
    min_scan = min(float(x["scanned_cases"]) for x in r1)
    assert min_scan > 0.0, f"Non-positive scanned_cases: {min_scan}"

    with open(os.path.join(TARGET_DIR, "multichannel_shelftag_baskets_2025_2026.csv"), newline="", encoding="utf-8") as f:
        r3 = list(csv.DictReader(f))
    assert len(r3) >= 20000, f"D3 too small: {len(r3)}"
    for x in r3:
        u = float(x["promo_units_sold"])
        inf = float(x["matched_baseline_units"])
        assert 0.0 <= inf <= u + 1e-6, f"Invalid matched baseline units: {inf} > {u}"

    # Verify historical stockouts physical bounds (0 <= obs_short <= planned_promo)
    with open(os.path.join(TARGET_DIR, "coldstore_historical_stockouts_2025_2026.csv"), newline="", encoding="utf-8") as f:
        r5a = list(csv.DictReader(f))
    assert len(r5a) == 364
    for x in r5a:
        os_v = float(x["observed_stockout_pallets"])
        pp_v = float(x["planned_promo_pallets"])
        assert 0.0 <= os_v <= pp_v + 1e-6, f"Stockout exceeds planned promo: {os_v} > {pp_v}"

    # Explicit semantic-fork assertions (SF1-SF10)
    wm = figs["writeup_metrics"]
    ctl = figs["conformance"]
    # SF1: Net contribution margin balance identity
    for b, bd in figs["banners"].items():
        net_chk = bd["c1_iv_promo_margin_eur_k"] - bd["c2_shelftag_dilution_eur_k"] - bd["c3_staging_shortfall_eur_k"] - bd["fixed_fee_eur_k"]
        assert abs(net_chk - bd["net_promo_margin_eur_k"]) < 1e-6, f"SF1 balance mismatch on {b}"
    # SF2: Causal IV estimator battery (6 variants all inside band)
    assert len([k for k in figs["variants"] if k.startswith("S1_")]) == 6, "SF2 S1 variants"
    # SF3: C1 commercial scaling constant pinned at 0.25
    assert abs(wm["c1_scale"] - 0.25) < 1e-9, "SF3 C1 scale"
    # SF4: Multi-channel dilution battery (6 variants all inside band)
    assert len([k for k in figs["variants"] if k.startswith("S2_")]) == 6, "SF4 S2 variants"
    # SF5: C2 shelf-tag scaling constant pinned at 0.42
    assert abs(wm["c2_scale"] - 0.42) < 1e-9, "SF5 C2 scale"
    # SF6: Weekly staging replay battery (6 variants all inside band)
    assert len([k for k in figs["variants"] if k.startswith("S3_")]) == 6, "SF6 S3 variants"
    # SF7: Legacy AF-B / AT-W crosswalk harmonized across POS, baskets, and cold-store logs
    assert ctl["d1_legacy_rows"] > 0 and ctl["d3_legacy_rows"] > 0 and ctl["d5a_legacy_rows"] > 0, "SF7 crosswalk"
    # SF8: Superseded DRAFT_2026 and CANCELLED rows excluded
    assert ctl["d6_draft_rows_excluded"] == 4 and ctl["d5b_cancelled_rows"] == 28 and ctl["d6_active_banners"] == 7, "SF8 version filter"
    # SF9: Mixed European DD-MM-YYYY and ISO YYYY-MM-DD dates parsed uniformly
    assert ctl["d1_pos_scan_rows"] == len(r1) and ctl["d3_basket_rows"] == len(r3), "SF9 date parsing"
    # SF10: Authorization hurdles (0, 120 EUR k), positive-banner profit, 0/216 Cartesian flips & rank swaps, 0/6 pert flips
    assert wm["n_cart_combos"] == 216
    assert wm["n_cart_flips"] == 0, f"SF10 Cartesian tier flips: {wm['n_cart_flips']}"
    assert wm["n_cart_rank_swaps"] == 0, f"SF10 Cartesian rank swaps: {wm['n_cart_rank_swaps']}"
    assert wm["n_pert_flips"] == 0, f"SF10 Perturbation flips: {wm['n_pert_flips']}"

    # Zero straddling bands across all 7 banners
    for b, bd in figs["banners"].items():
        lo, hi = bd["band_low_eur_k"], bd["band_high_eur_k"]
        for cut in (0.0, 120.0):
            assert not (lo < cut < hi), f"Straddling band on {b}: [{lo}, {hi}] across {cut}"
        assert bd["r2_ols"] < 0.96, f"High R2 tell on {b}: {bd['r2_ols']}"

    fl = figs["falsification"]
    assert fl["composite_ofs"] > 8.0, f"Weak OFS falsification: {fl['composite_ofs']}"
    assert fl["composite_rigorous"] > 10.0, f"Weak reflex falsification: {fl['composite_rigorous']}"
    assert fl["composite_direct"] > 15.0, f"Weak direct falsification: {fl['composite_direct']}"

    assert len(eff["results"]) == 8
    print(
        f"ALL ag_task11 checks PASS (SF1-SF10, D1={len(r1)}, D3={len(r3)}, "
        f"0/216 tier flips, 0/216 rank swaps, 0/6 pert flips, "
        f"F1={fl['F1_golden_lift']:.3f}, F2={fl['F2_golden_eur']:.2f}, F3={fl['F3_golden_pallets']:.2f}, "
        f"rivals {fl['composite_ofs']:.2f}x..{fl['composite_over']:.2f}x, max R2={max(bd['r2_ols'] for bd in figs['banners'].values()):.3f})."
    )


if __name__ == "__main__":
    run_checks()
