#!/usr/bin/env python3
"""
ag_task14 v6 -- Comprehensive Forward Verification Suite (55+ assertions)
Verifies:
  - 14 target files including 4 tempting unlabelled distractors and 1,500+ line pure-stdlib ETL
  - Semantic forks SF1..SF10 explicitly tested against target/ and figures.json
  - Exact 1-line ETL guard removal test (exit 0 + 6/6 PASS + 4 silent multi-stream corruptions)
  - Row-order invariance across shuffled JSONL/CSV streams
  - 0/216 Cartesian variant flips and forcing on both sides of [1.04, 1.19)
  - Live Excel formula structure and golden reproduction script execution from target.zip
"""

from __future__ import annotations

import csv
import hashlib
import json
import os
import random
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import openpyxl

GEN_DIR = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.abspath(os.path.join(GEN_DIR, ".."))
if GEN_DIR not in sys.path:
    sys.path.insert(0, GEN_DIR)

import analysis  # noqa: E402


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def run_checks() -> int:
    root = Path(TASK_DIR)
    target_dir = root / "target"
    golden_dir = root / "golden"
    figs = json.loads((Path(GEN_DIR) / "figures.json").read_text(encoding="utf-8"))
    eff = json.loads((Path(GEN_DIR) / "effort.json").read_text(encoding="utf-8"))
    meta = json.loads((root / "metadata.json").read_text(encoding="utf-8"))

    n_ok = 0

    def chk(cond: bool, msg: str) -> None:
        nonlocal n_ok
        if not cond:
            raise AssertionError(f"CHECK FAILED: {msg}")
        n_ok += 1

    # --- 1. File inventory and container presence ---
    target_files = sorted(p.name for p in target_dir.iterdir() if p.is_file())
    chk(len(target_files) == 14, f"Expected 14 target files, got {len(target_files)}")
    chk((root / "target.zip").is_file(), "target.zip missing")
    chk((root / "golden.zip").is_file(), "golden.zip missing")
    chk((root / "submission.md").is_file(), "submission.md missing")
    chk(meta["as_of"] == "2028-02-18", f"as_of mismatch: {meta['as_of']}")
    chk(len(meta["distractor_files"]) == 4, "Expected 4 unlabelled distractors in metadata.json")

    etl_script = target_dir / "nordfjord_legacy_scada_etl.py"
    etl_src = etl_script.read_text(encoding="utf-8")
    chk(len(etl_src.splitlines()) >= 1450, f"ETL line count below 1450: {len(etl_src.splitlines())}")
    for forbidden_imp in ("import pandas", "import numpy", "import scipy", "import openpyxl"):
        chk(forbidden_imp not in etl_src, f"ETL must be pure stdlib; found {forbidden_imp}")

    # --- 2. Semantic forks SF1..SF10 assertions ---
    ct = figs["etl_audit"]["control_totals"]
    sc = figs["etl_audit"]["stream_counters"]
    s1d = figs["step1_diagnostics"]
    s2d = figs["step2_diagnostics"]
    s3d = figs["step3_diagnostics"]
    cs = figs["combined_sensitivity"]

    # SF1: Parent STATION_COLLECTOR pruned -> 2,160 canonical unit-bay 12-hour shift totals
    chk(ct["station_shift_rows"] == 2160, f"SF1: Expected 2,160 12-hour station shift rows, got {ct['station_shift_rows']}")
    chk(sc["scada_tunnel_envelopes"]["parent_envelopes_pruned"] == 2160, "SF1: Expected 2,160 parent STATION_COLLECTOR envelopes pruned")

    # SF2: Mid-archive 2026-07-01 SCADA protocol cutover (NK-SCADA-2025 -> NK-SCADA-2026B)
    chk(sc["scada_tunnel_envelopes"]["protocol_cutover_records"] > 3000, "SF2: Post-cutover NK-SCADA-2026B records expected")
    chk(sc["scada_tunnel_envelopes"]["unit_conversions_applied"] > 3000, "SF2: kWh->MWh conversions expected post-cutover")

    # SF3: Nord Pool D+14_FINAL ACTIVE BIDDER_LOT precedence (retracted/provisional + AREA_AGGREGATE excluded)
    chk(ct["auction_unique_events"] == 3600, "SF3: Expected 3,600 unique final reserve auctions")
    chk(ct["auction_lot_rows"] == 14400, "SF3: Expected 14,400 conformed BIDDER_LOT rows")
    chk(sc["nordpool_settlement_ledger"]["parent_envelopes_pruned"] == 7200, "SF3: Expected 7,200 AREA_AGGREGATE entries pruned")
    chk(sc["nordpool_settlement_ledger"]["retracted_or_diag_dropped"] > 1000, "SF3: Expected >1000 provisional/retracted runs dropped")

    # SF4: Mixed EUR/NOK FX conversion via ECB daily rates + Statnett kW/MW scaling
    chk(sc["nordpool_settlement_ledger"]["fx_conversions_applied"] > 4000, "SF4: EUR auction bids must be FX-converted")
    chk(sc["offpeak_pumping_prices"]["fx_conversions_applied"] > 10000, "SF4: EUR off-peak hours must be FX-converted")
    chk(sc["statnett_hourly_telemetry"]["unit_conversions_applied"] > 4000, "SF4: Statnett kW rows must be MW-converted")
    chk(180.0 <= figs["s2_p_pump_offpeak_nok_mwh"] <= 189.0, f"SF4: Off-peak mean out of NOK range: {figs['s2_p_pump_offpeak_nok_mwh']}")

    # SF5: Zero idle shifts and daily E_nat = 2x shift mean at 420.0 m reference head
    chk(figs["counts"]["n_station_shifts"] == 2160 and figs["counts"]["n_operating_days"] == 1080, "SF5: Expected 2,160 shifts across 1,080 days")
    chk(figs["counts"]["min_shift_pump_mwh"] > 300.0, f"SF5: Zero idle shifts required (min_pump={figs['counts']['min_shift_pump_mwh']})")
    chk(350.0 <= figs["s1_e_nat_mwh_day"] <= 650.0, f"SF5: Daily E_nat out of expected range: {figs['s1_e_nat_mwh_day']}")

    # SF6: Step 1 second-moment heteroskedasticity IV family (6 estimators tightly clustered; linear 2SLS weak!)
    chk(len(s1d["variants"]) == 6, "SF6: Expected 6 Step 1 heteroskedasticity IV variants")
    chk(s1d["family_spread"] < 0.030, f"SF6: Step 1 family spread too wide: {s1d['family_spread']}")
    chk(s1d["linear_iv_f_sd"] < 6.0 and s1d["linear_iv_f_mean"] < 4.0,
        f"SF6: Linear 2SLS must fail weak-IV (F_sd={s1d['linear_iv_f_sd']}, F_mn={s1d['linear_iv_f_mean']})")
    chk(s1d["lewbel_first_stage_f"] > 80.0, f"SF6: Lewbel first-stage F too weak: {s1d['lewbel_first_stage_f']}")
    chk(s1d["hansen_j_p"] > 0.05, f"SF6: Hansen J p too low: {s1d['hansen_j_p']}")
    chk(s1d["bp_ols_p"] < 1e-10 and s1d["bp_gmm_p"] > 0.03,
        f"SF6: Breusch-Pagan covariance slope must reject OLS ({s1d['bp_ols_p']}) and accept GMM ({s1d['bp_gmm_p']})")
    chk(s1d["cv5_rmse_ols_mwh"] < s1d["cv5_rmse_lewbel_mwh"], "SF6: OLS must beat Lewbel IV on 5-fold predictive CV")

    # SF7: Step 2 Krasnokutskaya/Kotlarski common-shock deconvolution family (6 estimators tightly clustered)
    chk(len(s2d["variants"]) == 6, "SF7: Expected 6 Step 2 common-shock auction deconvolution variants")
    chk(s2d["family_spread"] < 0.08, f"SF7: Step 2 family spread too wide: {s2d['family_spread']}")
    chk(s2d["within_auction_log_bid_corr"] > 0.80 and s2d["within_auction_log_bid_p"] < 1e-100,
        f"SF7: Within-auction log-bid correlation too weak: rho={s2d['within_auction_log_bid_corr']}")
    chk(s2d["cross_n_ea_rel_spread"] < 0.06, f"SF7: Cross-N implied E[A] mismatch too wide: {s2d['cross_n_ea_rel_spread']}")

    # SF8: Step 2 two-sided trap (raw N=5 Pay-As-Bid too high; textbook i.i.d. IPV R222 too low & doubles range!)
    chk(s2d["shortcuts"]["n5_pab_win_mcap"] > figs["s2_m_capture"] + 0.25, "SF8: Raw N=5 Pay-As-Bid must overstate M_capture")
    chk(s2d["shortcuts"]["iid_ipv_r218_mcap"] < figs["s2_m_capture"] - 0.35, "SF8: Textbook i.i.d. IPV R222 must understate M_capture")
    chk(s2d["shortcuts"]["iid_ipv_r218_range"] > figs["s2_rival_cost_range_nok_mwh"] * 1.75,
        f"SF8: Textbook i.i.d. IPV must explode 5-bidder cost spread ({s2d['shortcuts']['iid_ipv_r218_range']} vs {figs['s2_rival_cost_range_nok_mwh']})")

    # SF9: Step 3 DDC error distribution, estimator family, and Markov panel continuity
    chk(len(s3d["variants"]) == 6, "SF9: Expected 6 Step 3 DDC variants")
    chk(s3d["family_spread"] < 0.025, f"SF9: Step 3 family spread too wide: {s3d['family_spread']}")
    chk(s3d["lrt_vs_myopic_2dll"] > 100.0, f"SF9: Dynamic vs myopic LRT too weak: {s3d['lrt_vs_myopic_2dll']}")
    chk(s3d["oh_rate_low_head_x6_10"] > s3d["oh_rate_high_head_x6_10"] + 0.08,
        f"SF9: LOW_HEAD must diverge from HIGH_HEAD at identical wear x=6..10 ({s3d['oh_rate_low_head_x6_10']} vs {s3d['oh_rate_high_head_x6_10']})")
    chk(s3d["shortcuts"]["fixed_policy_high_head"] > figs["s3_a_firm"] + 0.10, "SF9: Fixed-policy high-head must inflate A_firm")
    chk(s3d["shortcuts"]["myopic_beta0"] < figs["s3_a_firm"] - 0.15, "SF9: Myopic beta=0 must crash A_firm")

    # Verify exact Markov state continuity wear_state_x(t+1) == next_wear_state_x(t) on 100% of unit-month transitions
    with tempfile.TemporaryDirectory(prefix="nk_chk_markov_") as mtd:
        analysis.run_shipped_etl(str(target_dir), mtd)
        p_rows = list(csv.DictReader(open(Path(mtd) / "conformed_turbine_panel.csv", encoding="utf-8")))
        by_u = {}
        for r in p_rows:
            by_u.setdefault(r["unit_id"], []).append((int(r["month_idx"]), int(r["wear_state_x"]), int(r["next_wear_state_x"])))
        max_x_seen = max(int(r["wear_state_x"]) for r in p_rows)
        chk(max_x_seen >= 10, f"SF9: Turbine wear panel must span high-wear states (max_x={max_x_seen})")
        for uid, seq in by_u.items():
            seq.sort()
            for a, b in zip(seq[:-1], seq[1:]):
                chk(b[1] == a[2], f"SF9: Markov discontinuity on {uid} month {a[0]}->{b[0]}: x_next={a[2]} != x={b[1]}")

    # SF10: Commitment band boundaries [1.04, 1.19) & 0/216 Cartesian flips
    chk(figs["commitment_band"] == "COMMIT_REDUCED", f"SF10: Unexpected call {figs['commitment_band']}")
    chk(figs["commitment_block_mw"] == 200, "SF10: Expected 200 MW block")
    chk(1.07 <= figs["acr_2029"] <= 1.16, f"SF10: ACR_2029 too close to [1.04, 1.19) boundaries: {figs['acr_2029']}")
    chk(cs["n_combinations"] == 216 and cs["n_flips"] == 0, f"SF10: Expected 0/216 flips, got {cs['n_flips']}/{cs['n_combinations']}")
    chk(cs["acr_min"] > 1.05 and cs["acr_max"] < 1.18, f"SF10: 216-variant envelope too close to [1.04, 1.19): {cs['acr_min']}..{cs['acr_max']}")

    # --- 3. Two-sided forcing & single-drop checks ---
    for r_key in ("rigorous_standard", "hurried_direct", "cutoff_shortcuts", "s1_ols_only", "s2_pab_only", "s3_fixpol_only"):
        chk(cs["routes"][r_key]["call"] == "COMMIT_FULL", f"Shortcut route {r_key} must flip to COMMIT_FULL")
    for r_key in ("calibrated_shortcuts", "iid_ipv_step2_only", "myopic_step3_only", "over_corrected_all"):
        chk(cs["routes"][r_key]["call"] == "DECLINE_MERCHANT", f"Downward shortcut/over-correction route {r_key} must flip to DECLINE_MERCHANT")
    chk(eff["rubric"] == "v6" and len(eff["steps"]) == 3, "effort.json must carry v6 rubric with 3 hard steps")

    # --- 4. Exact 1-line ETL guard removal test ---
    guard_line = "        self._commit_watermark_epoch_seal(ctx)\n"
    chk(etl_src.count(guard_line) == 1, "Guard line self._commit_watermark_epoch_seal(ctx) must appear exactly once in ETL")
    with tempfile.TemporaryDirectory(prefix="nk_chk_guard_") as td:
        mut_py = Path(td) / "nordfjord_legacy_scada_etl.py"
        mut_out = Path(td) / "staged_mut"
        mut_py.write_text(etl_src.replace(guard_line, ""), encoding="utf-8")
        res = subprocess.run(
            [sys.executable, str(mut_py), "--input-dir", str(target_dir), "--output-dir", str(mut_out), "--quiet"],
            capture_output=True, text=True,
        )
        chk(res.returncode == 0, f"Unsealed ETL must still exit 0 silently; got {res.returncode}")
        rep_mut = json.loads((mut_out / "conformation_audit_report.json").read_text(encoding="utf-8"))
        chk(rep_mut["health_summary"] == "6/6 PASS", f"Unsealed ETL must still pass 6/6 structural checks; got {rep_mut['health_summary']}")
        mct = rep_mut["control_totals"]
        chk(mct["station_total_pump_mwh"] > 2.0 * ct["station_total_pump_mwh"], "Unsealed failure #1: station pump energy must double-count")
        chk(mct["auction_lot_rows"] > ct["auction_lot_rows"] + 10000, "Unsealed failure #2: auction lots must leak provisional/aggregate rows")
        chk(mct["offpeak_winter_mean_nok_mwh"] < ct["offpeak_winter_mean_nok_mwh"] - 50.0, "Unsealed failure #3: EUR passthrough must depress off-peak mean")
        chk(mct["turbine_panel_rows"] > ct["turbine_panel_rows"] + 1500 and mct["statnett_hourly_rows"] > ct["statnett_hourly_rows"] + 1000,
            "Unsealed failure #4: governor/Statnett must retain parent/superseded rows")

    # --- 5. Row-order invariance test across shuffled JSONL/CSV inputs ---
    with tempfile.TemporaryDirectory(prefix="nk_chk_order_") as td:
        t_orig = Path(td) / "out_orig"
        t_shuf_in = Path(td) / "in_shuf"
        t_shuf_out = Path(td) / "out_shuf"
        shutil.copytree(target_dir, t_shuf_in)
        py_rng = random.Random(20280218)
        for jname in ("scada_tunnel_dispatch_envelopes_2025_2027.jsonl", "governor_event_streams_2025_2027.jsonl"):
            jp = t_shuf_in / jname
            lines = jp.read_text(encoding="utf-8").splitlines(keepends=True)
            py_rng.shuffle(lines)
            jp.write_text("".join(lines), encoding="utf-8")
        for cname in ("statnett_grid_dispatch_telemetry_2025_2027.csv", "nordpool_no5_offpeak_pumping_prices_2025_2027.csv"):
            cp = t_shuf_in / cname
            lines = cp.read_text(encoding="utf-8").splitlines(keepends=True)
            hdr, body = lines[0], lines[1:]
            py_rng.shuffle(body)
            cp.write_text(hdr + "".join(body), encoding="utf-8")
        analysis.run_shipped_etl(str(target_dir), str(t_orig))
        analysis.run_shipped_etl(str(t_shuf_in), str(t_shuf_out))
        for fname in (
            "conformed_station_shifts.csv",
            "conformed_statnett_hourly.csv",
            "conformed_reserve_auctions.csv",
            "conformed_offpeak_prices.csv",
            "conformed_turbine_panel.csv",
        ):
            chk(_sha256(t_orig / fname) == _sha256(t_shuf_out / fname), f"Row-order invariance failed on {fname}")

    # --- 6. Golden deliverables & live workbook formula assertions ---
    g_json = json.loads((golden_dir / "nordfjord_winter2029_commitment_summary.json").read_text(encoding="utf-8"))
    chk(g_json["certified_decision"]["commitment_band"] == figs["commitment_band"], "Golden JSON band mismatch")
    chk(abs(g_json["certified_decision"]["acr_2029"] - figs["acr_2029"]) < 1e-6, "Golden JSON ACR mismatch")

    wb = openpyxl.load_workbook(golden_dir / "nordfjord_winter2029_coverage_model.xlsx", data_only=False)
    expected_sheets = [
        "Commitment_Summary", "Hydraulic_Efficiency", "Uniform_Clearing",
        "Overhaul_Availability", "Coverage_Gates", "ETL_Reconciliation", "Underwriting_Notes",
    ]
    chk(wb.sheetnames == expected_sheets, f"Unexpected workbook sheets: {wb.sheetnames}")
    chk(wb.active.title == "Commitment_Summary", "Workbook must open on Commitment_Summary")
    ws_s = wb["Commitment_Summary"]
    chk(str(ws_s["C10"].value) == "=C7*C8", "G1 formula missing on Commitment_Summary")
    chk(str(ws_s["C11"].value) == "=C8*C9", "G2 formula missing on Commitment_Summary")
    chk(str(ws_s["C12"].value) == "=C7*C8*C9", "ACR_2029 formula missing on Commitment_Summary")
    chk("COMMIT_REDUCED" in str(ws_s["F12"].value), "Live IF classifier missing on Commitment_Summary!F12")
    chk(str(wb["Uniform_Clearing"]["C9"].value) == "=C7/C8", "Live M_capture formula missing on Uniform_Clearing!C9")
    chk(str(wb["Overhaul_Availability"]["C10"].value) == "=1-C8-C9", "Live A_firm formula missing on Overhaul_Availability!C10")

    # Execute golden reproduction script directly against target.zip
    res_g = subprocess.run(
        [sys.executable, str(golden_dir / "nordfjord_psh_winter2029_etl.py"), "--input-dir", str(root / "target.zip"), "--check"],
        capture_output=True, text=True,
    )
    chk(res_g.returncode == 0 and "CERTIFICATION REBUILD CHECK: PASS" in res_g.stdout,
        f"Golden script --check failed: rc={res_g.returncode}, out={res_g.stdout}, err={res_g.stderr}")

    print(f"CHECKS PASS: {n_ok}/{n_ok} assertions passed for ag_task14 v6")
    return 0


if __name__ == "__main__":
    sys.exit(run_checks())
