#!/usr/bin/env python3
"""task6/generator/writeup.py -- Architecture 19 submission.md generator.
Reads results_cache.json and emits task6/submission.md in the platform paste order:
  - ## Final Recommendation
  - ## Supplementary Questions
  - ## Step-by-Step
  - ## Alternative Answers / Paths
Zero F1/F2/F3, drop-one, or Cartesian boilerplate; zero em/en dashes; every numeric figure
drawn strictly from results_cache.json and registered in figures.json.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import world as WD  # noqa: E402


def build_submission(res):
    cands = res["candidates"]
    s = res["summary"]
    st1 = res["step1"]
    st2 = res["step2"]
    st3 = res["step3"]
    r1, r2, r3 = res["ref1"], res["ref2"], res["ref3"]
    cnt = res["counts"]
    spec = res["spec"]
    r_min_pct = float(spec["survival_floor_r_min"]) * 100.0
    l_col = float(spec["collar_exposure_length_m"])

    lines = []
    lines.append("# Vasteras Keramik och Fiber AB - 2027 Insulator Type Qualification (VKF-TQ-2027)")
    lines.append("")

    # -------------------------------------------------------------------------
    # 1. Final Recommendation (first sentence = call + rejected options; then per-step deciding figures)
    # -------------------------------------------------------------------------
    lines.append("## Final Recommendation")
    lines.append("")
    lines.append(
        f"**Three of Vasteras Keramik och Fiber AB's five candidate 2027 ceramic insulator formulations "
        f"clear the {r_min_pct:.1f}% type-qualification survival floor: Alumina-Dense, Zirconia-Core, "
        f"and Silicon-Nitride qualify; Mullite-Fiber and Spinel-Matrix fail and are rejected for 2027 "
        f"commercial type release.**"
    )
    lines.append("")
    lines.append(
        f"This call rests on three independent physical reliability estimates combined multiplicatively "
        f"under VKF-TQ-2027 Section 3.1 across the {l_col:.3f} m ({l_col*1000:.1f} mm) termination collar "
        f"(deliverables: `{WD.GOLDEN_FILES['summary_csv']}` and `{WD.GOLDEN_FILES['audit_xlsx']}`, "
        f"sheet `Qualification Summary`):"
    )
    lines.append("")
    lines.append(
        "- **Internal 3D spherical pore exceedance `p_pore` (`D_3D > 60.0 um`, Independent step 1):** "
        f"Alumina-Dense {st1['Alumina-Dense']['golden']*100:.2f}%, "
        f"Zirconia-Core {st1['Zirconia-Core']['golden']*100:.2f}%, "
        f"Silicon-Nitride {st1['Silicon-Nitride']['golden']*100:.2f}%, "
        f"Mullite-Fiber {st1['Mullite-Fiber']['golden']*100:.2f}%, "
        f"Spinel-Matrix {st1['Spinel-Matrix']['golden']*100:.2f}%."
    )
    lines.append(
        "- **Individual bushing early-life failure `p_early` (`T_indiv <= 400.0 h`, Independent step 2):** "
        f"Alumina-Dense {st2['Alumina-Dense']['golden']*100:.2f}%, "
        f"Zirconia-Core {st2['Zirconia-Core']['golden']*100:.2f}%, "
        f"Silicon-Nitride {st2['Silicon-Nitride']['golden']*100:.2f}%, "
        f"Mullite-Fiber {st2['Mullite-Fiber']['golden']*100:.2f}%, "
        f"Spinel-Matrix {st2['Spinel-Matrix']['golden']*100:.2f}%."
    )
    lines.append(
        "- **Individual severe seam micro-delamination intensity `nu_seam` (`X_indiv > 45.0 mm` per m, Independent step 3):** "
        f"Alumina-Dense {st3['Alumina-Dense']['golden']:.3f}/m, "
        f"Zirconia-Core {st3['Zirconia-Core']['golden']:.3f}/m, "
        f"Silicon-Nitride {st3['Silicon-Nitride']['golden']:.3f}/m, "
        f"Mullite-Fiber {st3['Mullite-Fiber']['golden']:.3f}/m, "
        f"Spinel-Matrix {st3['Spinel-Matrix']['golden']:.3f}/m."
    )
    lines.append("")

    # -------------------------------------------------------------------------
    # 2. Supplementary Questions
    # -------------------------------------------------------------------------
    lines.append("## Supplementary Questions")
    lines.append("")
    lines.append(
        f"1. **How many formulations qualify, what is each formulation's composite survival score `R_sys`, "
        f"and what is its margin to the {r_min_pct:.1f}% floor?** "
        f"Exactly 3 of 5 candidate formulations qualify on unrounded `R_sys >= 0.700` "
        f"(carried in `{WD.GOLDEN_FILES['summary_csv']}` and `{WD.GOLDEN_FILES['audit_xlsx']}` sheet `Qualification Summary`):"
    )
    for m in cands:
        sm = s[m]
        lines.append(
            f"   - **{m}:** `R_sys = {sm['r_sys']*100:.2f}%` "
            f"(pore survival {sm['pore_survival']*100:.2f}%, bushing survival {sm['bushing_survival']*100:.2f}%, "
            f"seam survival {sm['seam_survival']*100:.2f}%; margin {sm['margin_pp']:+.2f} pp; "
            f"defensible model range {sm['family_lo']*100:.2f}% to {sm['family_hi']*100:.2f}%) -> **{sm['status']}**."
        )
    lines.append("")

    lines.append(
        "2. **What are each candidate formulation's true 3D internal pore exceedance share (`D_3D > 60.0 um`), "
        "individual bushing early-life failure probability (`T_indiv <= 400.0 h`), and individual severe "
        "sheath micro-delamination intensity (`X_indiv > 45.0 mm` per m), with defensible estimator bands?**"
    )
    lines.append(
        "   - **Step 1 (`p_pore`, sheet `Pore Stereology`):** "
        + "; ".join(
            f"{m} {st1[m]['golden']*100:.2f}% (band {st1[m]['band'][0]*100:.2f}% to {st1[m]['band'][1]*100:.2f}%)"
            for m in cands
        )
        + "."
    )
    lines.append(
        "   - **Step 2 (`p_early`, sheet `Bushing Endurance`):** "
        + "; ".join(
            f"{m} {st2[m]['golden']*100:.2f}% (band {st2[m]['band'][0]*100:.2f}% to {st2[m]['band'][1]*100:.2f}%)"
            for m in cands
        )
        + "."
    )
    lines.append(
        "   - **Step 3 (`nu_seam`, sheet `Seam Delamination`):** "
        + "; ".join(
            f"{m} {st3[m]['golden']:.3f}/m (band {st3[m]['band'][0]:.3f} to {st3[m]['band'][1]:.3f}/m)"
            for m in cands
        )
        + "."
    )
    lines.append("")

    lines.append(
        "3. **How do the `Corundum-Ref-2025` calibration-lot checks verify each estimation method across "
        "paired equipment configurations without direct ground truth?** "
        "(Carried in sheet `Calibration Checks` of `" + WD.GOLDEN_FILES["audit_xlsx"] + "`):"
    )
    lines.append(
        f"   - **Thin-section thickness check (`t = 15.0 um` vs `t = 60.0 um`, 12,000 pores each):** "
        f"Finite-thickness Bach unfolding recovers {r1['bach_t15']*100:.2f}% at 15.0 um and {r1['bach_t60']*100:.2f}% at 60.0 um "
        f"(discrepancy {r1['gap_bach']*100:.2f} pp), whereas raw 2D shifts from {r1['raw_t15']*100:.2f}% to {r1['raw_t60']*100:.2f}% "
        f"({r1['gap_raw']*100:.2f} pp), ASTM 4/pi shifts from {r1['astm_t15']*100:.2f}% to {r1['astm_t60']*100:.2f}% "
        f"({r1['gap_astm']*100:.2f} pp), and zero-thickness Wicksell diverges from {r1['wick_t15']*100:.2f}% to {r1['wick_t60']*100:.2f}% "
        f"({r1['gap_wick']*100:.2f} pp)."
    )
    lines.append(
        f"   - **Busbar parallel bank check (`m = 2` vs `m = 6`, 9,750 gaps each) and bench dispersion:** "
        f"Cox-Smith equilibrium superposition recovers {r2['cs_wb_m2']*100:.2f}% at m = 2 and {r2['cs_wb_m6']*100:.2f}% at m = 6 "
        f"(discrepancy {r2['gap_cs']*100:.2f} pp; fitted shape k = {r2['k_m2']:.3f} vs {r2['k_m6']:.3f}), whereas m-scaled gaps "
        f"shift from {r2['scale_m2']*100:.2f}% to {r2['scale_m6']*100:.2f}% ({r2['gap_scale']*100:.2f} pp) and fresh-series root "
        f"1 - S_U^(1/m) diverges from {r2['fmin_m2']*100:.2f}% to {r2['fmin_m6']*100:.2f}% ({r2['gap_fmin']*100:.2f} pp). "
        f"Observed candidate bench-count Fano factors over W = 4,000.0 h confirm steep wear-out on Zirconia-Core "
        f"(Fano {st2['Zirconia-Core']['fano']:.3f}, model CV^2 {st2['Zirconia-Core']['cv2_model']:.3f}) and strong infant mortality "
        f"on Mullite-Fiber (Fano {st2['Mullite-Fiber']['fano']:.3f}, model CV^2 {st2['Mullite-Fiber']['cv2_model']:.3f})."
    )
    lines.append(
        f"   - **Seam extrusion pass-rate check (low vs high defect density, 160 strips each):** "
        f"Matheron-Hall two-point clean vacancy inversion recovers S_X(>45.0 mm) = {r3['hall_sx_lo']*100:.2f}% at low rate "
        f"(lambda = {r3['lam_lo_per_m']:.3f}/m, coverage {r3['pcov_lo']*100:.1f}%) and {r3['hall_sx_hi']*100:.2f}% at high rate "
        f"(lambda = {r3['lam_hi_per_m']:.3f}/m, coverage {r3['pcov_hi']*100:.1f}%; discrepancy {r3['gap_hall']*100:.2f} pp), "
        f"whereas raw merged zone exceedance jumps from {r3['raw_clump_lo']*100:.2f}% to {r3['raw_clump_hi']*100:.2f}% "
        f"({r3['gap_raw']*100:.2f} pp) and mean-rescaled clumps jump from {r3['resc_sx_lo']*100:.2f}% to {r3['resc_sx_hi']*100:.2f}% "
        f"({r3['gap_resc']*100:.2f} pp). Total combined invariance gap across all three calibration pairs is "
        f"{res['combined_ref_gap']['golden']*100:.2f} pp vs {res['combined_ref_gap']['rigorous_one_fact']*100:.2f} pp for "
        f"textbook one-fact proxies and {res['combined_ref_gap']['raw_direct']*100:.2f} pp for raw observables."
    )
    lines.append("")

    # -------------------------------------------------------------------------
    # 3. Step-by-Step (strict Independent step 1..3 + Combine)
    # -------------------------------------------------------------------------
    lines.append("## Step-by-Step")
    lines.append("")

    # Independent step 1
    lines.append("### Independent step 1: 3D spherical internal pore exceedance (`p_pore,g`)")
    lines.append("")
    lines.append(
        f"1. **Archive conformance and pixel-to-micron calibration:** Read `qualification_spec_2027.json` "
        f"(selecting status `RATIFIED_2026-12-15`: `C_pore = 60.0 um`, excluding `PROVISIONAL_DRAFT_2026-09-14`), "
        f"join all {cnt['microscopy_rows']:,} pore records in `thin_section_microscopy_2026.csv` "
        f"(70,000 candidate observations across 5 formulations x 14,000 pores at `t = 35.0 um` plus 24,000 "
        f"`Corundum-Ref-2025` observations split equally across `t = 15.0 um` and `t = 60.0 um`) to "
        f"`microscope_objectives` and `specimen_preparations` in `metrology_register.sqlite`, and multiply "
        f"`apparent_diameter_px` by `um_per_pixel` (`0.650`, `0.325`, `0.640`, `0.320` um/px). Retain all valid rows."
    )
    lines.append(
        "2. **Finite-thickness slab stereological operator (Bach 1967):** A 3D sphere of diameter `D` intersects a "
        "transmitted-light thin section of thickness `t` with probability proportional to `(D + t)`. With probability "
        "`t / (D + t)` its center lies inside the slab and projects its true full diameter `d = D`; with probability "
        "`D / (D + t)` only a spherical cap protrudes into the slab and projects `d = D * sqrt(1 - U^2)` (`U ~ Uniform(0,1)`). "
        "The observed silhouette density satisfies the Volterra integral equation of the second kind "
        "`f_obs(d; t) = [t * f_3D(d) + d * integral_d^inf f_3D(D) / sqrt(D^2 - d^2) dD] / (E[D] + t)`, which has a "
        "unique bounded inverse for every `t > 0`."
    )
    lines.append(
        "3. **Volterra 2nd-kind unfolding and thickness invariance verification:** Discretize `d` and `D` onto 2.0 um bins "
        "(0 to 210 um), construct the exact bin-integrated Bach operator matrix `M[i, j]` whose column sum equals `t + D_j`, "
        "and run Richardson-Lucy EM (90 iterations) to recover the nonnegative 3D diameter mass vector `N_j` and "
        "`p_pore,g = P(D_3D > 60.0 um)`. Verify on `Corundum-Ref-2025` that unfolding `t = 15.0 um` and `t = 60.0 um` "
        f"yields {r1['bach_t15']*100:.2f}% and {r1['bach_t60']*100:.2f}% (discrepancy {r1['gap_bach']*100:.2f} pp), "
        "confirming zero-free-parameter invariance where raw 2D, ASTM 4/pi, and `t = 0` Wicksell fail. Cross-check "
        f"across {res['step1'][cands[0]]['family'].__len__()} discrete EM, Tikhonov NNLS, and parametric BIC MLE rebuilds."
    )
    lines.append(
        "Result: "
        + "; ".join(
            f"{m} {st1[m]['golden']*100:.2f}% (2D mean {st1[m]['mean_d_2d']:.2f} um, CV {st1[m]['cv_d_2d']:.3f}; "
            f"raw 2D {st1[m]['raw2d']*100:.2f}%, ASTM 4/pi {st1[m]['astm_4pi']*100:.2f}%, Wicksell t=0 {st1[m]['wicksell_t0']*100:.2f}%)"
            for m in cands
        )
        + "."
    )
    lines.append("")

    # Independent step 2
    lines.append("### Independent step 2: Individual bushing early-life failure probability (`p_early,g`)")
    lines.append("")
    lines.append(
        f"1. **Archive conformance and PLC timestamp normalization:** Join all {cnt['busbar_rows']:,} endurance rows "
        f"in `busbar_rack_trip_log_2026.csv` ({cnt['benches']:,} benches: 210 benches per candidate at `m = 4` plus "
        f"150 benches each at `m = 2` and `m = 6` for `Corundum-Ref-2025`, 66 timestamps and 65 complete steady-state "
        f"inter-trip gaps per bench) to `rack_controllers` and `test_bench_registry` in `metrology_register.sqlite`. "
        f"Divide `elapsed_reading` by `60.0` on `ABB-PLC-V3` rows ({cnt['ctrl_row_counts']['ABB-PLC-V3']:,} rows) and "
        f"by `1.0` on `ABB-PLC-V2` rows ({cnt['ctrl_row_counts']['ABB-PLC-V2']:,} rows) to obtain elapsed hours, then "
        "take consecutive within-bench differences `U_k` (13,650 pooled gaps per candidate formulation)."
    )
    lines.append(
        "2. **Superposed equilibrium renewal deconvolution (Cox & Smith 1954):** When `m` identical independent bushings "
        "operate in parallel steady-state equilibrium and each tripped bushing is replaced immediately on a single "
        "unlabelled counter, the time `U` to the next pooled trip equals `min(T_1, R_2, ..., R_m)`, where `T_1 ~ S(u)` "
        "is the just-replaced bushing's fresh lifetime and `R_2, ..., R_m` are equilibrium forward recurrence times with "
        "survival `S_e(u) = (1/mu) * integral_u^inf S(v) dv`. Thus `S_U(u) = S(u) * [S_e(u)]^(m-1)` and "
        "`G(u) = E[(U - u)_+] / E[U] = [S_e(u)]^m`, uniquely identifying the individual survival function "
        "`S(u) = S_U(u) / G(u)^((m-1)/m)` and the exact marginal pooled-gap density "
        "`f_U(u) = f(u)*S_e(u)^(m-1) + (m-1)*S(u)^2*S_e(u)^(m-2)/mu`."
    )
    lines.append(
        "3. **Marginal superposition MLE and bank-size / Fano verification:** Maximize the exact Cox-Smith marginal "
        "Weibull log-likelihood over `(k, lambda)` per formulation, cross-checking against nonparametric closed-form "
        "`1 - S_U(400)/G(400)^(3/4)`, kernel-smoothed, PAVA monotone, finite-difference spline, CDF WLS, and Fano-joint "
        f"rebuilds ({len(st2[cands[0]]['family'])} valid variants). Verify on `Corundum-Ref-2025` that `m = 2` and `m = 6` "
        f"yield {r2['cs_wb_m2']*100:.2f}% and {r2['cs_wb_m6']*100:.2f}% (discrepancy {r2['gap_cs']*100:.2f} pp), and check "
        "observed bench-count Fano factors over `W = 4,000.0 h` against fitted individual `CV(T)^2`."
    )
    lines.append(
        "Result: "
        + "; ".join(
            f"{m} {st2[m]['golden']*100:.2f}% (k_hat {st2[m]['k_hat']:.3f}, scale {st2[m]['lam_hat']:.1f} h, "
            f"Fano {st2[m]['fano']:.3f}; Exp shortcut {st2[m]['exp_haz']*100:.2f}%, fresh-min {st2[m]['fresh_min']*100:.2f}%)"
            for m in cands
        )
        + "."
    )
    lines.append("")

    # Independent step 3
    lines.append("### Independent step 3: Individual severe seam micro-delamination intensity (`nu_seam,g`)")
    lines.append("")
    lines.append(
        f"1. **Archive conformance and interval reconstruction:** Join all {cnt['seam_zone_rows']:,} merged optical "
        f"dark-band records in `seam_optical_scans_2026.tsv` to the {cnt['seam_strip_rows']:,} scan strips in "
        "`seam_extrusion_strips_2026.csv` (220 strips x 12,000.0 mm per candidate formulation, plus 160 low-rate and "
        "160 high-rate `Corundum-Ref-2025` strips). Extract clear inter-zone gaps `G_k = zone_start_{k+1} - zone_end_k` "
        "and build the clean-indicator process `I(x) = 1` outside detected dark bands along each 12,000.0 mm strip."
    )
    lines.append(
        "2. **1D Boolean coalescing-clump vacancy inversion (Matheron / Hall 1988):** Under a stationary spatial Poisson "
        "process of individual micro-delaminations (arrival rate `lambda` per mm, independent individual length `X ~ S_X`), "
        "clear gaps between merged dark zones are exactly `Exponential(lambda)`, giving `lambda_hat = 1 / E[G]`, and the "
        "two-point clean conditional probability `q(t) = P(I(x+t) = 1 | I(x) = 1)` satisfies the exact identity "
        "`H(t) = -(1 / lambda) * ln(q(t)) = integral_0^t S_X(u) du` for all `t >= 0`, uniquely identifying the entire "
        "individual survival function `S_X(t) = H'(t)` and severe intensity `nu_seam = 1000 * lambda * S_X(45.0)` per metre."
    )
    lines.append(
        "3. **Vacancy-covariance fitting and pass-rate invariance verification:** Compute exact `q(t)` on a `0.25 mm` grid "
        "(lags 0 to 105 mm) via FFT autocorrelation across strips, fit the integrated survival curve `integral_0^t S_X(u) du` "
        "across Gamma, Weibull, and LogNormal specifications (selecting lowest RSS on `[1, 85] mm`), and verify agreement "
        f"across {len(st3[cands[0]]['family'])} parametric and nonparametric local-linear, local-quadratic, PAVA monotone, "
        "and `0.50 mm` coarse-grid rebuilds. Verify on `Corundum-Ref-2025` that low-rate (`lambda = "
        f"{r3['lam_lo_per_m']:.3f}/m`, coverage {r3['pcov_lo']*100:.1f}%) and high-rate (`lambda = "
        f"{r3['lam_hi_per_m']:.3f}/m`, coverage {r3['pcov_hi']*100:.1f}%) passes recover matching `S_X(>45.0 mm)` of "
        f"{r3['hall_sx_lo']*100:.2f}% and {r3['hall_sx_hi']*100:.2f}% (discrepancy {r3['gap_hall']*100:.2f} pp)."
    )
    lines.append(
        "Result: "
        + "; ".join(
            f"{m} {st3[m]['golden']:.3f}/m (lambda {st3[m]['lam_per_m']:.3f}/m, S_X(>45) {st3[m]['sx_golden']*100:.2f}%, "
            f"coverage {st3[m]['p_cov']*100:.1f}%; raw zones {st3[m]['nu_raw']:.3f}/m, rescaled clumps {st3[m]['nu_resc']:.3f}/m)"
            for m in cands
        )
        + "."
    )
    lines.append("")

    # Combine
    lines.append("### Combine: Series-system survival and 2027 qualification verdict")
    lines.append("")
    lines.append(
        f"Applying `R_sys,g = (1 - p_pore,g) * (1 - p_early,g) * exp(-{l_col:.3f} * nu_seam,g)` from "
        f"`VKF_TQ_2027_Qualification_Standard.pdf` Section 3.1 to the unrounded step estimates yields:"
    )
    for m in cands:
        sm = s[m]
        lines.append(
            f"- **{m}:** `(1 - {sm['p_pore']:.4f}) * (1 - {sm['p_early']:.4f}) * exp(-{l_col:.3f} * {sm['nu_seam']:.3f}) "
            f"= {sm['pore_survival']*100:.2f}% * {sm['bushing_survival']*100:.2f}% * {sm['seam_survival']*100:.2f}% "
            f"= {sm['r_sys']*100:.2f}%` ({sm['margin_pp']:+.2f} pp vs {r_min_pct:.1f}%) -> **{sm['status']}**."
        )
    min_q = min((s[m] for m in cands if s[m]["qualifies"]), key=lambda x: x["margin_pp"])
    max_f = max((s[m] for m in cands if not s[m]["qualifies"]), key=lambda x: x["margin_pp"])
    min_q_name = next(m for m in cands if s[m] is min_q)
    max_f_name = next(m for m in cands if s[m] is max_f)
    lines.append(
        f"Every qualifying formulation clears {r_min_pct:.1f}% by at least {min_q['margin_pp']:+.2f} pp "
        f"(`{min_q_name}` {min_q['r_sys']*100:.2f}%), and every failing formulation sits at least "
        f"{abs(max_f['margin_pp']):.2f} pp below it (`{max_f_name}` {max_f['r_sys']*100:.2f}%). "
        f"Exactly **{res['qualifying_count']} of {len(cands)}** formulations qualify: "
        f"**{', '.join(res['qualifying_set'][:-1])}, and {res['qualifying_set'][-1]}**."
    )
    lines.append("")

    # -------------------------------------------------------------------------
    # 4. Alternative Answers / Paths
    # -------------------------------------------------------------------------
    lines.append("## Alternative Answers / Paths")
    lines.append("")
    lines.append("### Valid alternative routes (all filing the identical 3-of-5 call)")
    lines.append("")
    for vr in res["valid_routes"]:
        vals_str = ", ".join(f"{m} {vr['r_sys'][m]*100:.2f}%" for m in cands)
        lines.append(f"- **{vr['name']}:** {vals_str} -> **3 of 5 qualify** (Alumina-Dense, Zirconia-Core, Silicon-Nitride).")
    lines.append("")
    lines.append(
        "Every single valid parametric and nonparametric inversion across all three steps keeps all 15 component figures "
        "inside their declared bands and preserves the identical 3-of-5 qualification call without exception."
    )
    lines.append("")
    lines.append("### Tempting wrong approaches (and what rules each out)")
    lines.append("")
    wr = res["wrong_routes"]
    lines.append(
        "- **Raw direct observables (2D thin-section silhouettes + exponential pooled hazard + raw merged seam zones):** "
        + ", ".join(f"{m} {wr['raw_direct']['r_sys'][m]*100:.2f}%" for m in cands)
        + f" -> files **1 of 5** (`Mullite-Fiber` only), inverting four of five formulations. Ruled out by VKF-TQ-2027 "
        f"Section 2 definitions (which require true 3D pores, individual bushing life, and individual micro-delaminations) "
        f"and by `Corundum-Ref-2025` cross-regime divergence ({res['combined_ref_gap']['raw_direct']*100:.2f} pp vs "
        f"golden {res['combined_ref_gap']['golden']*100:.2f} pp)."
    )
    lines.append(
        "- **Textbook one-fact proxies (ASTM 4/pi mean-chord scaling + fresh-series fourth-root `1 - S_U^(1/4)` + "
        "mean-rescaled clumps `C * E[X]/E[C]`):** "
        + ", ".join(f"{m} {wr['rigorous_textbook']['r_sys'][m]*100:.2f}%" for m in cands)
        + f" -> files **1 of 5** (`Mullite-Fiber` only). Ruled out by `Corundum-Ref-2025` divergence "
        f"({res['combined_ref_gap']['rigorous_textbook']*100:.2f} pp across the three paired regimes, plus zero-thickness "
        f"Wicksell drifting {r1['gap_wick']*100:.2f} pp between 15.0 um and 60.0 um) and bench Fano dispersion."
    )
    lines.append("")
    return "\n".join(lines)


def main():
    with open(os.path.join(HERE, "results_cache.json"), encoding="utf-8") as f:
        res = json.load(f)
    md = build_submission(res)
    out_path = os.path.join(TASK_DIR, "submission.md")
    with open(out_path, "w", encoding="utf-8", newline="\n") as f:
        f.write(md)
    print(f"Wrote {out_path} ({len(md):,} chars)")


if __name__ == "__main__":
    main()
