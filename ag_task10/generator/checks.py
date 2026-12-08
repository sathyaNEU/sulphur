#!/usr/bin/env python3
"""Comprehensive statistical, physical, conservation, and semantic-fork checks for ag_task10 v2."""
import csv
import json
import os
import zipfile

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
    assert len(tnames) == 12, f"Expected 12 files in target.zip, got {len(tnames)}"

    with zipfile.ZipFile(GOLDEN_ZIP) as zf:
        gnames = sorted(zf.namelist())
    assert gnames == [
        "vestland_cat_capital_2027.pptx",
        "vestland_cat_capital_2027.xlsx",
    ], f"Unexpected golden files: {gnames}"

    # Verify two large messy CSVs (>= 20,000 rows) & zero bypass/validation-handle columns
    with open(os.path.join(TARGET_DIR, "active_policy_register_2026.csv"), newline="", encoding="utf-8") as f:
        r_pol = list(csv.DictReader(f))
    assert len(r_pol) >= 20000, f"Policies too small: {len(r_pol)}"
    assert "elevation_band" not in r_pol[0] and "elevation_m" not in r_pol[0], "Policy elevation leak!"

    with open(os.path.join(TARGET_DIR, "historical_storm_claims_2014_2025.csv"), newline="", encoding="utf-8") as f:
        r_clm = list(csv.DictReader(f))
    assert len(r_clm) >= 20000, f"Claims too small: {len(r_clm)}"
    assert "demand_surge" not in r_clm[0] and "elevation_band" not in r_clm[0], "Claim bypass column leak!"
    assert all(x["claim_status"] == "CLOSED_PAID" for x in r_clm), "Zero censoring violated!"

    # Verify SF1-SF7 semantic-fork invariants
    wm = figs["writeup_metrics"]
    ctl = figs["conformance"]
    g = figs["golden"]
    # SF1: Active 2027 zones (DRAFT_2026 & expired treaty excluded) & capital balance identity
    assert ctl["draft_zones_excluded"] == 4 and ctl["expired_treaties_excluded"] == 1 and ctl["active_zones"] == 7
    for z, zr in figs["zones"].items():
        gross_chk = zr["dmg_200_ksqm"] * zr["unit_cost_200_k"]
        assert abs(gross_chk - zr["gross_loss_200_m"]) < 1e-4, f"SF1 gross mismatch on {z}"
        net_chk = zr["allocated_capital_nok_m"] - zr["gross_loss_200_m"] + zr["treaty_recovery_200_m"]
        assert abs(net_chk - zr["net_margin_m"]) < 1e-4, f"SF1 net mismatch on {z}"
    # SF2: Treaty layer terms pinned (175 xs 155, pro rata by zone gross loss)
    assert abs(wm["treaty_attach"] - 155.0) < 1e-6 and abs(wm["treaty_limit"] - 175.0) < 1e-6
    tot_tr = sum(figs["zones"][z]["treaty_recovery_200_m"] for z in figs["zones"])
    assert abs(tot_tr - g["C3_remaining_treaty_m"]) < 1e-4, "SF2 pro-rata treaty sum mismatch"
    # SF3: Unweighted portfolio mean & total capital shortfall (< 0.0 NOK M)
    zvals = [figs["zones"][z]["net_margin_m"] for z in figs["zones"]]
    assert abs(sum(zvals) / 7.0 - g["A_portfolio_mean_margin_m"]) < 1e-4
    assert abs(sum(max(0.0, -v) for v in zvals) - g["A_total_shortfall_m"]) < 1e-4
    # SF4, SF5, SF6: 6 admitted rebuild variants per stump, 0/216 tier flips, 0/216 rank swaps, 0/6 pert flips
    assert len([k for k in figs["variants"] if k.startswith("S1_")]) == 6
    assert len([k for k in figs["variants"] if k.startswith("S2_")]) == 6
    assert len([k for k in figs["variants"] if k.startswith("S3_")]) == 6
    assert wm["n_cart_combos"] == 216
    assert wm["n_cart_flips"] == 0, f"Cart flips: {wm['n_cart_flips']}"
    assert wm["n_cart_rank_swaps"] == 0, f"Rank swaps: {wm['n_cart_rank_swaps']}"
    assert wm["n_pert_flips"] == 0, f"Pert flips: {wm['n_pert_flips']}"
    for z, zr in figs["zones"].items():
        lo, hi = zr["band_low_m"], zr["band_high_m"]
        for cut in (0.0, 35.0):
            assert not (lo < cut < hi), f"Straddling band on {z}: [{lo}, {hi}] across {cut}"
    # SF7: Legacy VK-Z1..VK-Z7 code & pre-2024 DD-MM-YYYY normalization verified
    assert ctl["pol_legacy_rows"] > 0 and ctl["claim_legacy_rows"] > 0 and ctl["gauge_legacy_rows"] > 0 and ctl["inland_legacy_rows"] > 0

    # Falsification dominance
    fl = figs["falsification"]
    assert fl["sum_golden"] < 8.0 and fl["sum_rigorous"] > 22.0 and fl["sum_ofs"] > 50.0 and fl["sum_reflex"] > 100.0
    assert len(eff["results"]) == 8

    print(
        f"ALL ag_task10 v2 checks PASS (12 files, policies={len(r_pol)}, claims={len(r_clm)}, "
        f"0/216 tier flips, 0/216 rank swaps, 0/6 pert flips, "
        f"F_sum={fl['sum_golden']:.2f}% vs rig={fl['sum_rigorous']:.2f}% / ofs={fl['sum_ofs']:.2f}% / ref={fl['sum_reflex']:.2f}%)."
    )


if __name__ == "__main__":
    run_checks()
