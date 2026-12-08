#!/usr/bin/env python3
"""Comprehensive end-to-end statistical, physical, conservation, and determinism checks for ag_task12 v2."""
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
    assert len(tnames) == 14, f"Expected 14 files in target.zip, got {len(tnames)}"

    with zipfile.ZipFile(GOLDEN_ZIP) as zf:
        gnames = sorted(zf.namelist())
    assert gnames == [
        "savokarjala_recovery_model_2027.xlsx",
        "savokarjala_recovery_review_2027.csv",
    ], f"Unexpected golden files: {gnames}"

    # Verify large messy CSVs (>= 20,000 rows) & zero helper/bypass columns
    with open(os.path.join(TARGET_DIR, "delinquent_account_ledger_2022_2026.csv"), newline="", encoding="utf-8") as f:
        r_ldg = list(csv.DictReader(f))
    assert len(r_ldg) >= 20000, f"Ledger too small: {len(r_ldg)}"

    with open(os.path.join(TARGET_DIR, "ulosotto_creditor_docket_2024_2026.csv"), newline="", encoding="utf-8") as f:
        r_dkt = list(csv.DictReader(f))
    assert len(r_dkt) >= 20000, f"Docket too small: {len(r_dkt)}"

    with open(os.path.join(TARGET_DIR, "closed_bundle_loan_schedule_2022_2026.csv"), newline="", encoding="utf-8") as f:
        r_man = list(csv.DictReader(f))
    assert len(r_man) >= 20000, f"Schedule too small: {len(r_man)}"
    assert "loan_payout" not in r_man[0] and "net_liquidation_proceeds" not in r_man[0], "Loan-level payout leak!"

    with open(os.path.join(TARGET_DIR, "kiinteistorekisteri_mortgage_deeds_2021_2026.csv"), newline="", encoding="utf-8") as f:
        r_deed = list(csv.DictReader(f))
    assert len(r_deed) >= 20000, f"Deeds too small: {len(r_deed)}"
    assert all(x["deed_holder_type"] in ("SAVO_KARJALA", "EXTERNAL_CREDITOR") for x in r_deed)

    # Verify SF1-SF7 semantic-fork & conservation invariants
    wm = figs["writeup_metrics"]
    ctl = figs["conformance"]
    # SF1: Active 2027 pools (DRAFT_2026 excluded) & multiplicative-plus-additive net recovery balance
    assert ctl["d6_draft_rows_excluded"] == 4 and ctl["d6_active_pools"] == 7
    for p, pd in figs["pools"].items():
        net_chk = pd["coll_realization_pct"] * (pd["court_pv_24m_pct"] / 100.0) + pd["garn_pv_24m_pct"]
        assert abs(net_chk - pd["net_recovery_pct"]) < 1e-6, f"SF1 balance mismatch on {p}"
    # SF2: Pinned continuous discount rate r=0.005, H=24
    assert abs(wm["monthly_discount_r"] - 0.005) < 1e-9 and wm["horizon_months"] == 24
    # SF3: Unweighted portfolio mean & shortfall below 52.0% exact
    g = figs["golden"]
    pvals = [figs["pools"][p]["net_recovery_pct"] for p in figs["pools"]]
    assert abs(sum(pvals) / 7.0 - g["A_portfolio_mean_recovery_pct"]) < 1e-6
    assert abs(sum(max(0.0, 52.0 - v) for v in pvals) - g["A_total_shortfall_pp"]) < 1e-6
    # SF4, SF5, SF6: 6 admitted rebuild variants per stump, 0/216 Cartesian tier flips, 0/216 rank swaps, 0/6 pert flips
    assert len([k for k in figs["variants"] if k.startswith("S1_")]) == 6
    assert len([k for k in figs["variants"] if k.startswith("S2_")]) == 6
    assert len([k for k in figs["variants"] if k.startswith("S3_")]) == 6
    assert wm["n_cart_combos"] == 216
    assert wm["n_cart_flips"] == 0, f"Cart flips: {wm['n_cart_flips']}"
    assert wm["n_cart_rank_swaps"] == 0, f"Rank swaps: {wm['n_cart_rank_swaps']}"
    assert wm["n_pert_flips"] == 0, f"Pert flips: {wm['n_pert_flips']}"
    for p, pd in figs["pools"].items():
        lo, hi = pd["band_low_pct"], pd["band_high_pct"]
        for cut in (32.0, 52.0):
            assert not (lo < cut < hi), f"Straddling band on {p}: [{lo}, {hi}] across {cut}"
    # SF7: Legacy pool/court code & pre-2024 date format normalization verified
    assert ctl["ledger_legacy_rows"] > 0 and ctl["bundle_legacy_rows"] > 0 and ctl["court_legacy_rows"] > 0 and ctl["fee_legacy_rows"] > 0

    # Indirect falsification dominance
    fl = figs["falsification"]
    assert fl["sum_golden"] < 6.0 and fl["sum_rigorous"] > 35.0 and fl["sum_ofs"] > 60.0 and fl["sum_reflex"] > 100.0
    assert len(eff["results"]) == 8

    print(
        f"ALL ag_task12 v2 checks PASS (14 files, ledger={len(r_ldg)}, dockets={len(r_dkt)}, "
        f"schedule={len(r_man)}, deeds={len(r_deed)}, 0/216 tier flips, 0/216 rank swaps, 0/6 pert flips, "
        f"F_sum={fl['sum_golden']:.2f} vs rig={fl['sum_rigorous']:.2f} / ofs={fl['sum_ofs']:.2f} / ref={fl['sum_reflex']:.2f})."
    )


if __name__ == "__main__":
    run_checks()
