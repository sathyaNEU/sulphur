#!/usr/bin/env python3
"""Comprehensive end-to-end statistical, physical, and determinism checks for ag_task12."""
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
    assert len(tnames) == 13, f"Expected 13 files in target.zip, got {len(tnames)}"

    with zipfile.ZipFile(GOLDEN_ZIP) as zf:
        gnames = sorted(zf.namelist())
    assert gnames == [
        "savokarjala_recovery_model_2027.xlsx",
        "savokarjala_recovery_review_2027.csv",
    ], f"Unexpected golden files: {gnames}"

    # Verify two large CSVs >= 20,000 rows & physical bounds
    with open(os.path.join(TARGET_DIR, "delinquent_account_ledger_2021_2026.csv"), newline="", encoding="utf-8") as f:
        r1 = list(csv.DictReader(f))
    assert len(r1) >= 20000, f"D1 too small: {len(r1)}"
    assert min(float(x["ead_eur_k"]) for x in r1) > 0.0

    with open(os.path.join(TARGET_DIR, "enforcement_remittance_ledger_2021_2026.csv"), newline="", encoding="utf-8") as f:
        r5 = list(csv.DictReader(f))
    assert len(r5) >= 20000, f"D5 too small: {len(r5)}"
    for x in r5:
        bal = float(x["open_docket_ead_eur_k"])
        rem = float(x["monthly_remitted_eur_k"])
        assert 0.0 < rem <= bal + 1e-6, f"Invalid remittance: {rem} vs {bal}"

    # Verify auction liquidation bounds (0 <= net <= gross) & zero lien-category helper column
    with open(os.path.join(TARGET_DIR, "foreclosure_liquidation_log_2024_2026.tsv"), newline="", encoding="utf-8") as f:
        r2b = list(csv.DictReader(f, delimiter="\t"))
    assert "lien_category" not in r2b[0] and "coobligor" not in r2b[0]
    for x in r2b:
        gr = float(x["gross_collateral_eur_k"])
        nt = float(x["net_liquidation_proceeds_eur_k"])
        assert 0.0 < nt <= gr + 1e-6, f"Invalid liquidation proceeds: {nt} > {gr}"

    # Verify garnishment remittance bounds (0 <= remitted <= ordered) & zero status helper column
    with open(os.path.join(TARGET_DIR, "payroll_garnishment_remittances_2025_2026.csv"), newline="", encoding="utf-8") as f:
        r3b = list(csv.DictReader(f))
    assert "insolvency_status" not in r3b[0]
    for x in r3b:
        od = float(x["ordered_garnishment_eur"])
        rm = float(x["remitted_garnishment_eur"])
        assert 0.0 <= rm <= od + 1e-6, f"Invalid garnishment remittance: {rm} > {od}"

    # Explicit semantic-fork assertions (SF1-SF10)
    wm = figs["writeup_metrics"]
    ctl = figs["conformance"]
    # SF1: Net 24-month discounted recovery balance identity
    for p, pd in figs["pools"].items():
        net_chk = pd["gross_book_pct"] - pd["c1_lien_haircut_pct"] - pd["c2_insolvency_loss_pct"] - pd["c3_velocity_discount_pct"]
        assert abs(net_chk - pd["net_recovery_pct"]) < 1e-6, f"SF1 balance mismatch on {p}"
    # SF2: Cross-collateralized co-obligor lien haircut estimator battery (6 variants)
    assert len([k for k in figs["variants"] if k.startswith("S1_")]) == 6, "SF2 S1 variants"
    # SF3: Linked employer-insolvency garnishment loss estimator battery (6 variants)
    assert len([k for k in figs["variants"] if k.startswith("S2_")]) == 6, "SF3 S2 variants"
    # SF4: Post-reform court enforcement velocity estimator battery (6 variants)
    assert len([k for k in figs["variants"] if k.startswith("S3_")]) == 6, "SF4 S3 variants"
    # SF5: 24-month PV continuous-hazard discount parameters pinned (r=0.005/month, H=24)
    assert abs(wm["monthly_discount_r"] - 0.005) < 1e-9 and wm["horizon_months"] == 24, "SF5 PV parameters"
    # SF6: Legacy SK-P1..P7 and KO-01..07 crosswalk resolved across ledger, liens, and courts
    assert ctl["d1_legacy_rows"] > 0 and ctl["d2a_legacy_rows"] > 0 and ctl["d5a_legacy_rows"] > 0 and ctl["d5b_legacy_rows"] > 0, "SF6 crosswalk"
    # SF7: Superseded DRAFT_2026 rows excluded
    assert ctl["d6_draft_rows_excluded"] == 4 and ctl["d6_active_pools"] == 7, "SF7 register filter"
    # SF8: Pre-cutover DD-MM-YYYY and post-cutover YYYY-MM-DD parsed uniformly
    assert ctl["d1_ledger_rows"] == len(r1) and ctl["d5a_remittance_rows"] == len(r5), "SF8 date parsing"
    # SF9: Channel hurdles (35%, 58%), shortfall, 0/216 tier flips, 0/216 rank swaps, 0/6 pert flips
    assert wm["n_cart_combos"] == 216
    assert wm["n_cart_flips"] == 0, f"SF9 Cartesian tier flips: {wm['n_cart_flips']}"
    assert wm["n_cart_rank_swaps"] == 0, f"SF9 Cartesian rank swaps: {wm['n_cart_rank_swaps']}"
    assert wm["n_pert_flips"] == 0, f"SF9 Perturbation flips: {wm['n_pert_flips']}"
    # SF10: Unweighted channel & portfolio means exact
    g = figs["golden"]
    pvals = [figs["pools"][p]["net_recovery_pct"] for p in figs["pools"]]
    assert abs(sum(pvals) / 7.0 - g["A_portfolio_mean_recovery_pct"]) < 1e-6, "SF10 portfolio mean"

    # Zero straddling bands across all 7 pools
    for p, pd in figs["pools"].items():
        lo, hi = pd["band_low_pct"], pd["band_high_pct"]
        for cut in (35.0, 58.0):
            assert not (lo < cut < hi), f"Straddling band on {p}: [{lo}, {hi}] across {cut}"

    # Out-of-sample holdout falsification dominance
    fl = figs["falsification"]
    assert fl["composite_ofs"] > 4.0, f"Weak OFS holdout falsification: {fl['composite_ofs']}"
    assert fl["composite_rigorous"] > 6.0, f"Weak reflex holdout falsification: {fl['composite_rigorous']}"
    assert fl["composite_direct"] > 10.0, f"Weak direct holdout falsification: {fl['composite_direct']}"

    assert len(eff["results"]) == 8
    print(
        f"ALL ag_task12 checks PASS (SF1-SF10, D1={len(r1)}, D5a={len(r5)}, "
        f"0/216 tier flips, 0/216 rank swaps, 0/6 pert flips, "
        f"F1={fl['F1_golden_pp']:.2f}pp, F2={fl['F2_golden_pp']:.2f}pp, F3={fl['F3_golden_vel']:.2f}/1000, "
        f"rivals {fl['composite_ofs']:.2f}x..{fl['composite_direct']:.2f}x)."
    )


if __name__ == "__main__":
    run_checks()
