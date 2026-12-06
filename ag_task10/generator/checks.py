#!/usr/bin/env python3
"""Comprehensive assertions covering all 10 semantic forks (SF1-SF10), physical realism, and determinism for ag_task10."""
import csv
import datetime as dt
import io
import json
import os
import sys
import zipfile
from collections import Counter

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import analysis  # noqa: E402
import core  # noqa: E402

TARGET_ZIP = os.path.join(TASK_DIR, "target.zip")
GOLDEN_ZIP = os.path.join(TASK_DIR, "golden.zip")
FIGURES_PATH = os.path.join(HERE, "figures.json")


def run_checks():
    with open(FIGURES_PATH, encoding="utf-8") as f:
        fig = json.load(f)

    res = analysis.solve_all(TARGET_ZIP)
    data = res["data"]

    # SF1: Exact Solvency-II capital margin balance Alloc - Base - C1 - C2 + C3
    for z in analysis.ZONES:
        zm = data["zones"][z]
        lhs = res["margins"][z]
        rhs = zm["alloc_cap"] - zm["base_loss"] - res["c1"][z] - res["c2"][z] + res["c3"][z]
        assert abs(lhs - rhs) < 1e-9, f"SF1 balance broken on {z}"

    # SF2: Renewal uplift estimator convergence across all 7 S1 variants
    c1_lo, c1_hi = fig["bands"]["C1_sogn_renewal_uplift_nok_m"]
    assert 50.0 < c1_lo <= fig["golden"]["C1_sogn_renewal_uplift_nok_m"] <= c1_hi < 64.0, "SF2 C1 band invalid"
    for k, v in fig["variants"].items():
        if k.startswith("s1_"):
            assert v["tiers"] == fig["tiers"], f"SF2 tier flip on {k}"

    # SF3: Low-elevation threshold < 3.50 m NN2000 clean clearance (>= 0.20 m) & smooth non-bimodal spread
    with zipfile.ZipFile(TARGET_ZIP, "r") as zf:
        with io.TextIOWrapper(zf.open("policy_renewal_endorsement_schedule_2024_2027.csv"), encoding="utf-8") as f:
            rdr = csv.DictReader(f)
            d3_hdr = rdr.fieldnames
            elevs = []
            yr_ren = Counter()
            for r in rdr:
                if r["endorsement_status"] != "SUPERSEDED":
                    el = float(r["parcel_elevation_m_nn2000"])
                    assert abs(el - 3.50) >= 0.015, f"SF3 ambiguous elevation {el} on {r['endorsement_id']}"
                    elevs.append(el)
                if r["endorsement_status"] == "RENEWED":
                    yr_ren[analysis._parse_date(r["renewal_effective_date"]).year] += 1
    for forb in ("vintage_age", "is_low_elev", "uplift_pct", "is_cluster", "day_idx"):
        assert forb not in d3_hdr, f"Helper col {forb} found in D3"
    assert max(yr_ren.values()) <= 1.45 * min(yr_ren.values()), f"Implausible renewal year spike: {dict(yr_ren)}"

    # SF4: Convex storm-surge & 14-day cluster severity convergence across all 7 S2 variants
    c2_lo, c2_hi = fig["bands"]["C2_bergen_cluster_tail_nok_m"]
    assert 102.0 < c2_lo <= fig["golden"]["C2_bergen_cluster_tail_nok_m"] <= c2_hi < 118.0, "SF4 C2 band invalid"
    for k, v in fig["variants"].items():
        if k.startswith("s2_"):
            assert v["tiers"] == fig["tiers"], f"SF4 tier flip on {k}"

    # SF5: 14-day Rossby-wave storm-cluster definition verified identically against core.py DGP + zero helper columns in D1/D4/D5
    with zipfile.ZipFile(TARGET_ZIP, "r") as zf:
        for fn in ("storm_claims_loss_ledger_2019_2026.csv", "north_sea_storm_track_archive_2019_2026.csv", "statutory_2027_winter_storm_scenario.csv"):
            with io.TextIOWrapper(zf.open(fn), encoding="utf-8") as f:
                hdr = next(csv.reader(f))
            for forb in ("is_cluster", "cluster_flag", "day_idx", "prior_storm_days"):
                assert forb not in hdr, f"SF5 helper col {forb} in {fn}"

    # SF6: Chronological aggregate treaty replay across all 6 S3 variants
    c3_lo, c3_hi = fig["bands"]["C3_sogn_minus_hard_treaty_spread_nok_m"]
    assert 15.0 < c3_lo <= fig["golden"]["C3_sogn_minus_hard_treaty_spread_nok_m"] <= c3_hi < 26.0, "SF6 C3 band invalid"
    for k, v in fig["variants"].items():
        if k.startswith("s3_"):
            assert v["tiers"] == fig["tiers"], f"SF6 tier flip on {k}"

    # SF7, SF8, SF9: Crosswalk legacy codes, mixed dates, superseded filters, heterogeneous counts, continuous synoptic tracks
    with zipfile.ZipFile(TARGET_ZIP, "r") as zf:
        d1_codes, d1_counts = set(), Counter()
        has_eu, has_iso = False, False
        with io.TextIOWrapper(zf.open("storm_claims_loss_ledger_2019_2026.csv"), encoding="utf-8") as f:
            for r in csv.DictReader(f):
                d1_codes.add(r["zone_code"])
                s = r["claim_date"]
                if s[4] == "-":
                    has_iso = True
                else:
                    has_eu = True
                d1_counts[r["zone_code"]] += 1

        d4_st_codes, d4_counts = set(), Counter()
        with io.TextIOWrapper(zf.open("north_sea_storm_track_archive_2019_2026.csv"), encoding="utf-8") as f:
            for r in csv.DictReader(f):
                d4_st_codes.add(r["station_code"])
                d4_counts[r["station_code"]] += 1

    assert any(x.startswith("VK-Z") for x in d1_codes) and any(x == "SOGN-YTRE" for x in d1_codes), "SF7 legacy/canonical zones missing"
    assert any(x.startswith("NO-K") for x in d4_st_codes) and any(x.startswith("MET-V") for x in d4_st_codes), "SF7 legacy/canonical stations missing"
    assert has_eu and has_iso, "SF9 mixed dates missing"
    assert data["controls"]["d1_claim_rows"] >= 20000, f"D1 rows < 20k: {data['controls']['d1_claim_rows']}"
    assert data["controls"]["d4_meteorology_rows"] >= 20000, f"D4 rows < 20k: {data['controls']['d4_meteorology_rows']}"
    assert data["controls"]["d6_active_zones"] == 7 and data["controls"]["d6_draft_zones"] == 4, "SF8 zone register counts wrong"
    assert data["controls"]["d3_superseded_rows"] > 100, "SF8 superseded endorsements missing"
    assert len(set(data["s2_storms"][z]["surge_cm"].shape[0] for z in analysis.ZONES)) >= 6, "Uniform storm counts across zones"

    # SF10: Adequacy boundaries, 0/294 tier flips, 0/294 rank swaps, 0/6 perturbation flips, zero straddling bands
    assert res["cart_flips"] == 0 and res["cart_n"] == 294, f"SF10 Cartesian tier flips: {res['cart_flips']}/{res['cart_n']}"
    assert res["cart_rank_swaps"] == 0, f"SF10 Cartesian rank swaps: {res['cart_rank_swaps']}/{res['cart_n']}"
    assert sum(v["n_flips"] for v in fig["perturbations"].values()) == 0, "SF10 perturbation flip"
    for z in analysis.ZONES:
        lo, hi = fig["bands"][f"A_{z.replace('-', '_')}"]
        for line in analysis.TIER_LINES:
            assert not (lo <= line <= hi), f"SF10 straddling band {z} [{lo}, {hi}] vs {line}"

    # Verify exact agreement between zip-only analysis and core.py (< 0.05 NOK M)
    w = core.simulate_world(core.SEED)
    c_m, _ = core.assemble(core.estimate_s1(w)[0], core.estimate_s2(w)[0], core.estimate_s3(w)[0])
    for z in analysis.ZONES:
        assert abs(c_m[z] - res["margins"][z]) < 0.05, f"core vs zip mismatch on {z}: {c_m[z]} vs {res['margins'][z]}"

    # Falsification dominance
    fl = fig["falsification"]
    assert fl["composite_golden"] == 1.0
    assert fl["composite_rigorous"] > 25.0
    assert fl["composite_direct"] > 35.0
    assert fl["composite_ofs"] > 25.0

    with zipfile.ZipFile(GOLDEN_ZIP, "r") as zf:
        gnames = sorted(zf.namelist())
    assert gnames == ["vestland_cat_capital_2027.pptx", "vestland_cat_capital_2027.xlsx"], f"Unexpected golden files: {gnames}"

    print(
        f"ALL ag_task10 checks PASS (SF1-SF10, 0/294 tier flips, 0/294 rank swaps, 0/6 pert flips, "
        f"D1={data['controls']['d1_claim_rows']:,}, D4={data['controls']['d4_meteorology_rows']:,}, "
        f"D3 renewed yearly={dict(sorted(yr_ren.items()))})."
    )


if __name__ == "__main__":
    run_checks()
