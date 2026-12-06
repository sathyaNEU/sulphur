#!/usr/bin/env python3
"""Comprehensive assertions covering all 10 semantic forks (SF1-SF10), Pass 3 physical realism, and determinism for ag_task9."""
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

    # SF1: Exact vertical freeboard balance identity (Z_crest - Z_design) - C1 - C2 + C3
    for c in analysis.COMPARTMENTS:
        a = data["assets"][c]
        lhs = res["freeboard"][c]
        rhs = (a["crest_nap_cm"] - a["design_datum_nap_cm"]) - res["c1"][c] - res["c2"][c] + res["c3"][c]
        assert abs(lhs - rhs) < 1e-9, f"SF1 balance broken for {c}"

    # SF2: Dual-aquifer seepage estimator convergence across all 7 S1 parametric & nonparametric variants
    c1_lo, c1_hi = fig["bands"]["C1_albl_seepage_head_cm"]
    assert 50.0 < c1_lo <= fig["golden"]["C1_albl_seepage_head_cm"] <= c1_hi < 58.0, "SF2 C1 band invalid"
    for k, v in fig["variants"].items():
        if k.startswith("s1_"):
            assert v["tiers"] == fig["tiers"], f"SF2 tier flip on {k}"

    # SF3: Perimeter aquifer breach coupling has > 1.2 m vertical separation on every single segment + heterogeneous counts
    with zipfile.ZipFile(TARGET_ZIP, "r") as zf:
        bh_ptop = {}
        with io.TextIOWrapper(zf.open("borehole_piezometer_stratigraphy_2022_2026.csv"), encoding="utf-8") as f:
            for row in csv.DictReader(f):
                bh_ptop[row["borehole_id"]] = float(row["pleistocene_top_m_nap"])
    for c in analysis.COMPARTMENTS:
        for seg in data["segments"][c]:
            gap_m = abs(seg["toe_m_nap"] - bh_ptop[seg["bh_id"]])
            assert gap_m > 1.2, f"SF3 ambiguous sheet-pile clearance {gap_m} m on {seg['segment_id']}"
    seg_counts = [len(data["segments"][c]) for c in analysis.COMPARTMENTS]
    assert len(set(seg_counts)) >= 4, f"Uniform perimeter segment counts across compartments: {seg_counts}"

    # SF4: Empirical pump H-Q curve & replay convergence across all 8 S2 parametric & nonparametric variants
    c2_lo, c2_hi = fig["bands"]["C2_krim_pump_storage_cm"]
    assert 44.0 < c2_lo <= fig["golden"]["C2_krim_pump_storage_cm"] <= c2_hi < 52.0, "SF4 C2 band invalid"
    for k, v in fig["variants"].items():
        if k.startswith("s2_"):
            assert v["tiers"] == fig["tiers"], f"SF4 tier flip on {k}"

    # SF5: Civil-works slippage survival convergence across all 7 S3 parametric & nonparametric variants
    c3_lo, c3_hi = fig["bands"]["C3_voor_minus_putt_capex_spread_cm"]
    assert 18.0 < c3_lo <= fig["golden"]["C3_voor_minus_putt_capex_spread_cm"] <= c3_hi < 31.0, "SF5 C3 band invalid"
    for k, v in fig["variants"].items():
        if k.startswith("s3_"):
            assert v["tiers"] == fig["tiers"], f"SF5 tier flip on {k}"

    # SF6: Commissioning deadline 2027-11-01 & right-censoring cutoff 2026-10-31 (zero helper columns, 0 spike, 0 dead gaps!)
    with zipfile.ZipFile(TARGET_ZIP, "r") as zf:
        with io.TextIOWrapper(zf.open("civil_works_closeout_ledger_2023_2026.csv"), encoding="utf-8") as f:
            rdr = csv.reader(f)
            d4_hdr = next(rdr)
            d4_rows = list(rdr)
        with io.TextIOWrapper(zf.open("capital_works_schedule_2026_2027.csv"), encoding="utf-8") as f:
            d5_hdr = next(csv.reader(f))
    for forbidden in ("slip_days", "avail_fu", "event_flag", "is_mature", "slack_days", "day_idx"):
        assert forbidden not in d4_hdr, f"SF6 helper col {forbidden} in D4"
        assert forbidden not in d5_hdr, f"SF6 helper col {forbidden} in D5a"
    assert all(r["obs_t"] >= 1.0 for r in data["contracts"]), "SF6 non-positive duration in D4"

    p_dates = sorted(analysis._parse_date(r[5]) for r in d4_rows)
    max_d4_gap = max((p_dates[i + 1] - p_dates[i]).days for i in range(len(p_dates) - 1))
    assert max_d4_gap < 65, f"D4 dead gap too large: {max_d4_gap} days"

    yr_counts = Counter(analysis._parse_date(r[5]).year for r in d4_rows)
    val_2026 = sum(int(r[8]) for r in d4_rows if analysis._parse_date(r[5]).year == 2026)
    assert yr_counts[2026] <= 1.35 * max(1, yr_counts[2025]), f"Implausible 2026 contract spike: {dict(yr_counts)}"
    assert val_2026 < 2.2e8, f"Implausible 2026 total contract value: EUR {val_2026:,.0f}"

    # SF7: Legacy station & compartment crosswalk completeness + unified NAP datum + M2 continuity across D1 & D3!
    st_cross = {f"NL-RM{i}": f"RWS-0{i}" for i in range(1, 8)} | {f"RWS-0{i}": f"RWS-0{i}" for i in range(1, 8)}
    comp_cross = {f"RM-P{i}": c for i, c in enumerate(["BIES-RIV", "HOEK-ZUID", "ALBL-NOORD", "VOOR-WEST", "KRIM-OOST", "SCHI-DOCK", "PUTT-MIDD"], 1)}
    comp_cross |= {c: c for c in analysis.COMPARTMENTS}

    with zipfile.ZipFile(TARGET_ZIP, "r") as zf:
        d1_map = {}
        d1_by_st = {}
        d1_codes = set()
        d1_counts = Counter()
        has_eu, has_iso = False, False
        with io.TextIOWrapper(zf.open("estuary_river_gauge_hydrographs_2022_2026.csv"), encoding="utf-8") as f:
            for r in csv.DictReader(f):
                s = r["observation_datetime"]
                if s[4] == "-":
                    has_iso = True
                else:
                    has_eu = True
                d1_codes.add(r["station_code"])
                st_c = st_cross[r["station_code"]]
                ts_iso = analysis._parse_dt(s)
                key = (st_c, ts_iso)
                assert key not in d1_map, f"SF9 duplicate D1 timestamp {key}"
                val = float(r["river_stage_nap_cm"])
                d1_map[key] = val
                d1_by_st.setdefault(st_c, []).append((dt.datetime.fromisoformat(ts_iso), val))
                d1_counts[st_c] += 1

        max_d1_1h_jump = 0.0
        for st_c, pts in d1_by_st.items():
            pts.sort(key=lambda x: x[0])
            for i in range(1, len(pts)):
                if (pts[i][0] - pts[i - 1][0]).total_seconds() == 3600:
                    max_d1_1h_jump = max(max_d1_1h_jump, abs(pts[i][1] - pts[i - 1][1]))

        d2_counts = Counter()
        with io.TextIOWrapper(zf.open("borehole_piezometer_stratigraphy_2022_2026.csv"), encoding="utf-8") as f:
            for r in csv.DictReader(f):
                d2_counts[comp_cross[r["compartment_code"]]] += 1

        seen_d3 = set()
        d3_counts = Counter()
        prev_by_comp = {}
        max_1h_jump = 0.0
        n_overlap = 0
        max_cross_diff = 0.0
        n_flat_shelf = 0
        with io.TextIOWrapper(zf.open("hourly_sluice_pump_scada_2022_2026.csv"), encoding="utf-8") as f:
            for r in csv.DictReader(f):
                ts_iso = analysis._parse_dt(r["timestamp_local"])
                ts_dt = dt.datetime.fromisoformat(ts_iso)
                c_can = comp_cross[r["compartment_code"]]
                st_c = st_cross[r["station_code"]]
                key = (c_can, ts_iso)
                assert key not in seen_d3, f"SF9 duplicate D3 timestamp {key}"
                seen_d3.add(key)
                d3_counts[c_can] += 1
                zt = float(r["ext_tide_nap_cm"])
                zin = float(r["inner_canal_nap_cm"])
                qin = float(r["inflow_runoff_m3s"])
                qsl = float(r["sluice_discharge_m3s"])
                qpmp = float(r["pump_discharge_m3s"])
                if qsl > 0.0:
                    assert zt < zin, f"Uphill gravity sluice drainage on {r['scada_id']}: ext={zt} >= inner={zin}"
                if r["pump_status"] == "STORM_EPISODE" and qsl > 0.0 and zin <= data["assets"][c_can]["norm_canal_nap_cm"] + 0.05 and qin <= data["assets"][c_can]["q_sluice_m3s"]:
                    assert qpmp == 0.0, f"Simultaneous pump+sluice at flat canal floor on {r['scada_id']}"
                if (st_c, ts_iso) in d1_map:
                    n_overlap += 1
                    max_cross_diff = max(max_cross_diff, abs(zt - d1_map[(st_c, ts_iso)]))
                if c_can in prev_by_comp:
                    pt, pzt, pst, eq_run = prev_by_comp[c_can]
                    if (ts_dt - pt).total_seconds() == 3600:
                        max_1h_jump = max(max_1h_jump, abs(zt - pzt))
                        if r["pump_status"] == "STORM_EPISODE" and pst == "STORM_EPISODE" and zt > 120.0 and abs(zt - pzt) < 0.05:
                            eq_run += 1
                            if eq_run >= 3:
                                n_flat_shelf += 1
                        else:
                            eq_run = 1
                    else:
                        eq_run = 1
                else:
                    eq_run = 1
                prev_by_comp[c_can] = (ts_dt, zt, r["pump_status"], eq_run)

    assert any(x.startswith("NL-RM") for x in d1_codes) and any(x.startswith("RWS-") for x in d1_codes), "SF7 legacy/canonical split missing"
    assert has_eu and has_iso, "SF9 mixed date formats missing"
    assert max_d1_1h_jump < 65.0, f"Unphysical 1-hour tide jump in D1: {max_d1_1h_jump:.1f} cm"
    assert max_1h_jump < 68.0, f"Unphysical 1-hour tide teleport in D3: {max_1h_jump:.1f} cm"
    assert n_flat_shelf == 0, f"Flat clamped storm tide shelf (>=3 consecutive equal hrs) detected in D3 ({n_flat_shelf})"
    assert n_overlap >= 4000, f"Too few synchronized D1+D3 storm hours: {n_overlap}"
    assert max_cross_diff <= 2.2, f"Cross-file D1 vs D3 stage contradiction: {max_cross_diff:.2f} cm"
    assert len(set(d1_counts.values())) >= 5, f"Uniform D1 station row counts: {dict(d1_counts)}"
    assert len(set(d2_counts.values())) >= 5, f"Uniform D2 comp row counts: {dict(d2_counts)}"
    assert len(set(d3_counts.values())) >= 5, f"Uniform D3 comp row counts: {dict(d3_counts)}"

    # SF8: Superseded asset & project version filtering + design_surge_excess matches D5b peak!
    assert data["controls"]["d6_active_compartments"] == 7 and data["controls"]["d6_draft_compartments"] == 4
    assert data["controls"]["d5a_active_projects"] == 14 and data["controls"]["d5a_superseded_projects"] == 4
    for c in analysis.COMPARTMENTS:
        ext_72, _ = data["design_hydro"][c]
        a = data["assets"][c]
        assert abs((float(np.max(ext_72)) - a["normal_river_datum_nap_cm"]) - a["design_surge_excess_cm"]) <= 0.2, (
            f"Unified NAP mismatch on {c}: D5b peak excess vs asset register"
        )

    # SF10: Statutory tier boundaries, zero straddling bands, 0/392 Cartesian tier flips & 0/392 rank swaps, 0/6 pert flips
    assert res["cart_flips"] == 0 and res["cart_n"] == 392, f"SF10 Cartesian flips: {res['cart_flips']}/{res['cart_n']}"
    assert res["cart_rank_swaps"] == 0, f"SF10 Cartesian rank swaps: {res['cart_rank_swaps']}/{res['cart_n']}"
    assert sum(v["n_flips"] for v in fig["perturbations"].values()) == 0, "SF10 perturbation flip detected"
    for c in analysis.COMPARTMENTS:
        fid = f"A_{c.replace('-', '_')}"
        lo, hi = fig["bands"][fid]
        for line in analysis.TIER_LINES:
            assert not (lo <= line <= hi), f"SF10 straddling band {c} [{lo}, {hi}] vs {line}"

    # Verify agreement between zip-only analysis and core.py within 0.05 cm
    w = core.simulate_world(core.SEED)
    c_fb, _ = core.assemble(core.estimate_s1(w)[0], core.estimate_s2(w)[0], core.estimate_s3(w)[0])
    for c in analysis.COMPARTMENTS:
        assert abs(c_fb[c] - res["freeboard"][c]) < 0.05, f"core vs zip mismatch on {c}: {c_fb[c]} vs {res['freeboard'][c]}"

    # Verify falsification F1-F3 dominance
    fl = fig["falsification"]
    assert fl["composite_golden"] == 1.0
    assert fl["composite_rigorous"] > 15.0
    assert fl["composite_direct"] > 20.0
    assert fl["composite_ofs"] > 8.0

    with zipfile.ZipFile(GOLDEN_ZIP, "r") as zf:
        gnames = sorted(zf.namelist())
    assert gnames == ["rijnmaas_freeboard_schedule_2027.csv", "rijnmaas_hydraulic_reconciliation_2027.xlsx"]

    print(
        f"ALL ag_task9 Pass 4 checks PASS (SF1-SF10, 0/392 tier flips, 0/392 rank swaps, 0/6 pert flips, "
        f"0 uphill sluice, 0 flat shelves, max D1 1h jump={max_d1_1h_jump:.1f}cm, max D3 1h jump={max_1h_jump:.1f}cm, "
        f"{n_overlap} synced D1/D3 storm hrs max diff={max_cross_diff:.2f}cm, D4 yearly={dict(sorted(yr_counts.items()))})."
    )


if __name__ == "__main__":
    run_checks()
