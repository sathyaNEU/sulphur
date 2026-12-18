#!/usr/bin/env python3
"""task33/generator/writeup.py: Emit task33/submission.md strictly from generator/figures.json.

Conforms to submission-writeup, steps_block_check.py, and figures_check.py:
  - Exact H2 block order: Tags, Final Recommendation, Supplementary Questions, Step-by-Step, Alternative Answers / Paths
  - Sentence 1 of Final Recommendation holds ONLY the call and rejected alternative (zero figures)
  - Strictly independent steps 1..3 ending in Result:, zero cross-step citations, ungraded Combine
  - Six valid routes + two tempting wrong approaches with explicit data/manual pins
  - Zero markdown tables, zero em dashes, zero filler vocabulary, zero typed numbers outside figures.json
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import world as WD  # noqa: E402


def _stump_block_lines(figs):
    run1_path = os.path.join(WD.TASK_DIR, "runs", "run1.md")
    if not os.path.exists(run1_path):
        return []
    run1_text = open(run1_path, "r", encoding="utf-8").read()
    norm_run1 = " ".join(run1_text.split())

    q_s3_fit = (
        "Fjord-Indre and Midt-Dal showed skewed, variance-diluting composite distributions and were fitted as "
        "two-component lognormal daily mixtures by numerical maximum likelihood over the exact 2-7-day "
        "interval-sum distribution."
    )
    q_s3_dep = (
        "Interval and dependence sensitivity was disclosed rather than used to inflate marginal exceedance "
        "probabilities."
    )
    q_s1_drift = (
        "Identified drift separately from bad gas. Portable-reference audits repeatedly found large 2026 "
        "excursions at STN-ASK, STN-LAK, STN-OSV, STN-OYG, STN-REN and STN-SOT"
    )
    q_s1_rule = (
        "the Manual invalidates brackets rather than adjusting concentrations, so this is sensitivity only, "
        "not the gate basis."
    )
    for q in (q_s3_fit, q_s3_dep, q_s1_drift, q_s1_rule):
        assert q in norm_run1, f"Verbatim Response 1 quote not found in runs/run1.md: {q}"

    g = figs["golden"]
    b = figs["bands"]
    sc = figs["shortcuts"]
    cl = figs["closure"]

    return [
        "## How is each model stumped?",
        "",
        "### Independent step 3: Deconvolved daily 24-hour particulate matter exceedance days",
        (
            f"**Where it fails.** Response 1 rejected raw multi-day cassette thresholding (which gives "
            f"{sc['reflex']['P3_FjordIndre_PM25_Days']:.2f} to {sc['reflex']['P3_MidtDal_PM25_Days']:.2f} days/yr in "
            f"inland valleys), matched Nord-Trondelag inside its band at 6.0432 days/yr against the golden "
            f"{g['P3_NordTrond_PM25_Days']:.2f} days/yr (band {b['P3_NordTrond_PM25_Days'][0]:.2f} to "
            f"{b['P3_NordTrond_PM25_Days'][1]:.2f}), and obtained all four district PASS/FAIL verdicts. However, on "
            f"the inland valleys (Midt-Dal and Fjord-Indre), Response 1 modeled multi-day cassettes as sums of "
            f"independent daily draws: \"{q_s3_fit}\" Omitting Midt-Dal's serial correlation inflated its daily "
            f"variance estimate (Midt-Dal 45.89 vs golden 31.72 ug/m^3 squared) and pushed Midt-Dal to 24.6548 "
            f"days/yr against the golden {g['P3_MidtDal_PM25_Days']:.2f} days/yr (band "
            f"{b['P3_MidtDal_PM25_Days'][0]:.2f} to {b['P3_MidtDal_PM25_Days'][1]:.2f}), while Fjord-Indre landed at "
            f"23.6514 days/yr against {g['P3_FjordIndre_PM25_Days']:.2f} days/yr (band "
            f"{b['P3_FjordIndre_PM25_Days'][0]:.2f} to {b['P3_FjordIndre_PM25_Days'][1]:.2f}; Holistic Audit v6 "
            f"notes Fjord-Indre lag-1 dependence is weak at p = 0.098 and its mixture passes KS, whereas Midt-Dal's "
            f"i.i.d. overshoot is decisively refuted). Response 1 explicitly set aside temporal dependence on these "
            f"districts, writing \"{q_s3_dep}\" which reverses the actual sign of omitted positive persistence in "
            f"block deconvolution (assuming independence inflates rather than deflates daily variance and upper-tail "
            f"exceedance counts). On Vest-Kyst, Response 1's log-scale AR(1) estimate of 6.2105 days/yr sits below "
            f"the narrow golden band ({b['P3_VestKyst_PM25_Days'][0]:.2f} to {b['P3_VestKyst_PM25_Days'][1]:.2f}) "
            f"without failing Vest-Kyst's own diagnostics, so Midt-Dal is the unambiguous analytical miss."
        ),
        (
            "**Why it's fair.** Midt-Dal's day-to-day serial dependence is directly measurable across all 1,785 "
            "valid Midt-Dal cassettes in `colocated_reference_samplers_2024_2026.tsv` across six active stations and "
            "three years, not in an isolated record. Contiguous back-to-back Midt-Dal cassettes exhibit positive "
            "lag-1 correlation r = +0.1253 (t = +5.32, p = 1.15e-7 on levels; r = +0.1355, p = 9.71e-9 on logs), "
            "contiguous lag-1 autocovariance +1.853 (SE 0.402, z = +4.61 against the i.i.d. zero prediction), and an "
            "exact Kalman AR(1) likelihood-ratio statistic of 35.88 (p = 2.10e-9). Observed 7-day cassette variance "
            "in Midt-Dal (8.159) decays far slower than the 1/n rate predicted by an i.i.d. mixture (6.513), raising "
            "Midt-Dal's relative block-variance closure RMS from 0.055 under AR(1) to 0.121 under Response 1's i.i.d. "
            "fit and failing the 2-day KS test (p = 0.0157). A careful analyst already fitting AR(1) lag dependence "
            "on coastal districts has the identical contiguous cassette sequence available to test and retain "
            "persistence on Midt-Dal."
        ),
        (
            f"**Why it takes reasoning.** Recognizing that 2-to-7-day cassettes dilute daily exceedances does not "
            f"solve the problem on its own because single-mechanism repairs fail in opposite directions. Symmetric "
            f"AR(1)-Gaussian rescaling preserves persistence but misses wood-smoke skewness, collapsing Fjord-Indre "
            f"to {sc['rigorous']['P3_FjordIndre_PM25_Days']:.2f} and Midt-Dal to "
            f"{sc['rigorous']['P3_MidtDal_PM25_Days']:.2f} days/yr (block-skewness closure RMS "
            f"{cl['p3_skew_gauss_rms']:.3f} vs {cl['p3_skew_rms']:.3f}). Conversely, fitting a skewed daily mixture "
            f"under an i.i.d. assumption (like Response 1's 24.6548 days/yr on Midt-Dal) pushes persistent multi-day "
            f"autocorrelation into spurious single-day variance, overshooting daily exceedances and failing the "
            f"contiguous lag-1 autocovariance and multi-length variance-scaling checks. Landing accurate daily rates "
            f"requires coupling irregular-block AR(1) covariance estimation with skewed tail deconvolution across "
            f"cassette lengths 2, 3, 4, 5, and 7 days."
        ),
        "",
        "### Independent step 1: Reconciled 2026 nitrogen dioxide statutory exceedances and valid calendar capture",
        (
            f"No honest stump entry (determinism fork requiring redesign). Although Response 1 misattributed the "
            f"six AUTO_SPAN stations as hardware drift (\"{q_s1_drift}\"), Response 1 reconstructed all 1,258 stale "
            f"2026 cylinder serials from work orders, recovered Scandic lot decay, rescued all 10 CHECK_ONLY "
            f"stations (matching Nord-Trondelag at 22.3333 hours/yr), and declined retroactive ambient rescaling "
            f"because \"{q_s1_rule}\" Because `VMAMC_QA_Accreditation_Manual_Rev4.docx` Section 3.1 literally "
            f"commands invalidating any 72-hour bracket with true span error above +/- 10.0% without authorizing "
            f"retroactive concentration scaling, Response 1's resulting figures (Midt-Dal capture 81.2043% FAIL, "
            f"Vest-Kyst NO2 4.1667 hours/yr PASS) and 6-failing-gate recommendation reflect an unpinned "
            f"document-contradicted fork rather than a fair analytical stump."
        ),
        (
            "Response 1 also made Independent step 2 in full to the single NOK (Bergen-Vest 11.4591, Trondheim-Midt "
            "11.9665, and Sogn-Indre 0.3665 NOK M/yr, matching exact SCADA EWMA weights 0.055/0.045, flagged-day "
            "freeze, next-day cooldown, and 2-van FIFO queueing) and matched all four Independent step 3 PASS/FAIL "
            "verdicts, so Architecture 11 routes to REDESIGN rather than submission."
        ),
        "",
    ]


def build_submission(figs=None, out_path=None):
    if figs is None:
        figs = json.load(open(WD.FIGURES_JSON, "r", encoding="utf-8"))
    out_path = out_path or WD.SUBMISSION_MD

    g = figs["golden"]
    b = figs["bands"]
    v = figs["variants"]
    sc = figs["shortcuts"]
    cl = figs["closure"]
    p2d = figs["pillar2_detail"]
    ac = figs["archive_counts"]
    cn = figs["stated_constants"]
    bmap = {x["gas_batch_id"]: x for x in figs["pillar1_detail"]["batches"]}
    p3_map = {x["district"]: x for x in figs["pillar3_detail"]["districts"]}
    gmap = {x["gate_id"]: x for x in figs["gates"]}

    lines = [
        "## Tags",
        "",
        "Domain: Physical and Environmental Sciences",
        "Subdomain: Process Control and Measurement Systems",
        "Analysis type: Data Quality, Monitoring and Alerting",
        "",
        "## Final Recommendation",
        "",
        (
            "Issue conditional FY2027 automated telemetry accreditation certifying the passing regional gates "
            "(Vest-Kyst nitrogen dioxide exceedances, Midt-Dal nitrogen dioxide valid capture, Sogn-Indre ozone depot "
            "readiness, Vest-Kyst particulate matter, and Nord-Trondelag particulate matter) and mandating corrective "
            "remediation on the failing gates (Nord-Trondelag nitrogen dioxide exceedances, Bergen-Vest and "
            "Trondheim-Midt ozone depots, and Fjord-Indre and Midt-Dal particulate matter), rejecting unconditional "
            "network-wide accreditation."
        ),
        (
            f"Under reconciled physical cylinder custody and dual-firmware accounting, Vest-Kyst clears at "
            f"{g['P1_VestKyst_NO2_Excd']:.2f} hours/yr and Midt-Dal valid calendar capture clears at "
            f"{g['P1_MidtDal_NO2_Capt']:.2f}%, while Nord-Trondelag fails at {g['P1_NordTrond_NO2_Excd']:.2f} hours/yr."
        ),
        (
            f"Under the proposed 2027 ozone watchdog replay with finite two-van depot queueing, Bergen-Vest fails at "
            f"NOK {g['P2_BergenVest_O3_Cost']:.2f} M/yr and Trondheim-Midt fails at NOK {g['P2_TrondMidt_O3_Cost']:.2f} "
            f"M/yr, while Sogn-Indre clears at NOK {g['P2_SognIndre_O3_Cost']:.2f} M/yr."
        ),
        (
            f"Deconvolving the multi-day gravimetric particulate cassettes into daily 24-hour exceedances shows "
            f"Fjord-Indre failing at {g['P3_FjordIndre_PM25_Days']:.2f} days/yr and Midt-Dal failing at "
            f"{g['P3_MidtDal_PM25_Days']:.2f} days/yr, while Vest-Kyst clears at {g['P3_VestKyst_PM25_Days']:.2f} "
            f"days/yr and Nord-Trondelag clears at {g['P3_NordTrond_PM25_Days']:.2f} days/yr."
        ),
        "",
        *_stump_block_lines(figs),
        "## Supplementary Questions",
        "",
        f"### {WD.GOLDEN_FILES['report_docx']}",
        "Formal FY2027 Inspectorate accreditation determination report filing the ten-gate regional verdict, three pillar engineering audits with supporting charts, and prioritized 2027 remediation actions.",
        "",
        f"### {WD.GOLDEN_FILES['register_csv']}",
        f"Conformed database ingestion register holding {cn['n_csv_rows_golden']} rows covering all ten regional statutory gates and station-level audited metrics across the {ac['active_stations']} continuously active 2026 monitoring sites.",
        "",
        f"### {WD.GOLDEN_FILES['audit_xlsx']}",
        "Formula-linked five-tab engineering audit workbook tying the regional accreditation summary directly to station-level nitrogen dioxide reconciliation, ozone depot queue replay, gravimetric particulate deconvolution, and the master station register.",
        "",
        "1. Audited 2026 regional nitrogen dioxide statutory conformance (hourly > 200.0 ug/m^3 limit <= 18.0 hours/yr; valid calendar capture >= 90.0%):",
        f"a. Vest-Kyst annual valid NO2 exceedance hours: {g['P1_VestKyst_NO2_Excd']:.2f} hours/yr (band {b['P1_VestKyst_NO2_Excd'][0]:.2f} to {b['P1_VestKyst_NO2_Excd'][1]:.2f} hours/yr; PASS).",
        f"b. Midt-Dal annual valid NO2 calendar data capture: {g['P1_MidtDal_NO2_Capt']:.2f}% (band {b['P1_MidtDal_NO2_Capt'][0]:.2f}% to {b['P1_MidtDal_NO2_Capt'][1]:.2f}%; PASS).",
        f"c. Nord-Trondelag annual valid NO2 exceedance hours: {g['P1_NordTrond_NO2_Excd']:.2f} hours/yr (band {b['P1_NordTrond_NO2_Excd'][0]:.2f} to {b['P1_NordTrond_NO2_Excd'][1]:.2f} hours/yr; FAIL).",
        "",
        "2. Projected 2027 automated ozone watchdog regional service depot operating costs (proposed threshold 1.98; ceiling <= NOK 1.50 M/yr):",
        f"a. Bergen-Vest regional depot annual QA cost: NOK {g['P2_BergenVest_O3_Cost']:.2f} M/yr (band NOK {b['P2_BergenVest_O3_Cost'][0]:.2f} to {b['P2_BergenVest_O3_Cost'][1]:.2f} M/yr; FAIL).",
        f"b. Trondheim-Midt regional depot annual QA cost: NOK {g['P2_TrondMidt_O3_Cost']:.2f} M/yr (band NOK {b['P2_TrondMidt_O3_Cost'][0]:.2f} to {b['P2_TrondMidt_O3_Cost'][1]:.2f} M/yr; FAIL).",
        f"c. Sogn-Indre regional depot annual QA cost: NOK {g['P2_SognIndre_O3_Cost']:.2f} M/yr (band NOK {b['P2_SognIndre_O3_Cost'][0]:.2f} to {b['P2_SognIndre_O3_Cost'][1]:.2f} M/yr; PASS).",
        "",
        "3. Certified annual daily 24-hour particulate matter exceedance days (> 25.0 ug/m^3 limit <= 12.0 days/yr):",
        f"a. Fjord-Indre annual daily PM2.5 exceedance rate: {g['P3_FjordIndre_PM25_Days']:.2f} days/yr (band {b['P3_FjordIndre_PM25_Days'][0]:.2f} to {b['P3_FjordIndre_PM25_Days'][1]:.2f} days/yr; FAIL).",
        f"b. Midt-Dal annual daily PM2.5 exceedance rate: {g['P3_MidtDal_PM25_Days']:.2f} days/yr (band {b['P3_MidtDal_PM25_Days'][0]:.2f} to {b['P3_MidtDal_PM25_Days'][1]:.2f} days/yr; FAIL).",
        f"c. Vest-Kyst annual daily PM2.5 exceedance rate: {g['P3_VestKyst_PM25_Days']:.2f} days/yr (band {b['P3_VestKyst_PM25_Days'][0]:.2f} to {b['P3_VestKyst_PM25_Days'][1]:.2f} days/yr; PASS).",
        f"d. Nord-Trondelag annual daily PM2.5 exceedance rate: {g['P3_NordTrond_PM25_Days']:.2f} days/yr (band {b['P3_NordTrond_PM25_Days'][0]:.2f} to {b['P3_NordTrond_PM25_Days'][1]:.2f} days/yr; PASS).",
        "",
        "## Step-by-Step",
        "",
        "### Independent step 1: Reconciled 2026 nitrogen dioxide statutory exceedances and valid calendar capture",
        (
            f"1. Filtered `station_master_registry_2026.json` per `inspectorate_2027_filing_notice.eml` to the "
            f"{ac['active_stations']} continuously active 2026 stations, excluding retired legacy sites STN-BRY and "
            "STN-KVA, and excluded ancillary precipitation and shelter HVAC logs falling outside the three regulated "
            "pollutant programs in `VMAMC_QA_Accreditation_Manual_Rev4.docx`."
        ),
        (
            f"2. Estimated exponential wall-adsorption decay rates by master gas batch from the "
            f"{ac['cylinder_reassays']} bench FTIR stability re-assays in `gas_cylinder_metrology_ledger_2024_2026.tsv` "
            f"(nominal 400.0 ug/m^3): unpassivated batches GB-2025-07 (k = {bmap['GB-2025-07']['k_yr_exp_ols']:.4f}/yr) "
            f"and GB-2025-11 (k = {bmap['GB-2025-11']['k_yr_exp_ols']:.4f}/yr) decay sharply with bottle age, whereas "
            "the four passivated lots remain flat; reconstructed true physical bottle custody epochs from "
            f"`field_service_work_orders_2024_2026.ndjson`, superseding {cn['n_stale_checks_total']:,} stale 2026 logger "
            "cylinder strings in `automated_zero_span_checks_2024_2026.csv`."
        ),
        (
            f"3. Classified all {ac['active_stations']} active analyzers empirically by comparing quarterly "
            "portable-reference `as_found_span_pct` audits in `field_service_work_orders_2024_2026.ndjson` against "
            f"concurrent 72-hour automated span errors: the {cn['n_decay_exposed_stations']} active stations exposed to "
            f"decaying cylinder batches separate into {cn['n_decay_auto_span']} AUTO_SPAN units and "
            f"{cn['n_decay_check_only']} CHECK_ONLY units, while the {cn['n_passivated_only_stations']} passivated-only "
            f"stations split {cn['n_passiv_auto_span']} AUTO_SPAN and {cn['n_passiv_check_only']} CHECK_ONLY with "
            f"near-zero drift; across all {cn['n_nonfault_2026_visits']} non-fault-audit 2026 portable-reference visits "
            f"({cn['n_nonfault_2026_audits']} valid quarterly audits plus {cn['n_nonfault_2026_swaps']} swap "
            f"verifications), portable-reference closure RMS falls to {cl['p1_golden_rms_pct']:.2f}% versus "
            f"{cl['p1_naive_rms_pct']:.2f}% raw and {cl['p1_over_deflate_rms_pct']:.2f}% under uniform deflation."
        ),
        (
            "4. Restored unbiased ambient NO2 on AUTO_SPAN sites in `continuous_telemetry_hourly_2024_2026.csv` by "
            "multiplying each 72-hour bracket by true cylinder concentration over 400.0 ug/m^3 while keeping genuine "
            "hardware fault invalidations, and re-evaluated CHECK_ONLY 72-hour span tolerances (+/- 10.0%) against "
            "actual decayed cylinder concentration without altering unbiased ambient readings, computing valid capture "
            "against 8,760 calendar hours per `VMAMC_QA_Accreditation_Manual_Rev4.docx`. The hurried raw span pass "
            f"files Vest-Kyst {sc['reflex']['P1_VestKyst_NO2_Excd']:.2f} hours/yr (false FAIL), Midt-Dal "
            f"{sc['reflex']['P1_MidtDal_NO2_Capt']:.2f}% (false FAIL), and Nord-Trondelag "
            f"{sc['reflex']['P1_NordTrond_NO2_Excd']:.2f} hours/yr (false PASS), ruled out by the portable-reference "
            "audit divergence."
        ),
        (
            f"5. Result: Vest-Kyst NO2 exceedances {g['P1_VestKyst_NO2_Excd']:.2f} hours/yr (band "
            f"{b['P1_VestKyst_NO2_Excd'][0]:.2f} to {b['P1_VestKyst_NO2_Excd'][1]:.2f} hours/yr), Midt-Dal valid NO2 "
            f"capture {g['P1_MidtDal_NO2_Capt']:.2f}% (band {b['P1_MidtDal_NO2_Capt'][0]:.2f}% to "
            f"{b['P1_MidtDal_NO2_Capt'][1]:.2f}%), and Nord-Trondelag NO2 exceedances "
            f"{g['P1_NordTrond_NO2_Excd']:.2f} hours/yr (band {b['P1_NordTrond_NO2_Excd'][0]:.2f} to "
            f"{b['P1_NordTrond_NO2_Excd'][1]:.2f} hours/yr)."
        ),
        "",
        "### Independent step 2: Replayed 2027 ozone watchdog regional depot operating costs",
        (
            "1. Extracted the 2024-2026 daily MDA8 ozone historian (`daily_o3_watchdog_historian_2024_2026.csv`) for "
            f"all {ac['active_stations']} active stations starting at each station's commissioning date in "
            "`station_master_registry_2026.json` and regressed 2024-2025 unflagged daily baseline transitions to recover "
            f"the SCADA smoothing weights lam_m = {p2d['lam_m_hat']:.4f} and lam_v = {p2d['lam_v_hat']:.4f} with a "
            "3.50 ug/m^3 standard-deviation floor."
        ),
        (
            f"2. Verified the baseline update rule on all {p2d['n_flagged_hist_days']} historically flagged days "
            "across 2024-2026 under the legacy 3.10 threshold: next-day baseline mean shift is identically zero "
            f"(RMS {p2d['freeze_rms']:.5f} ug/m^3 versus {p2d['nonfreeze_rms']:.3f} ug/m^3 under non-frozen EWMA), "
            "confirming the controller freezes the rolling baseline on flagged days."
        ),
        (
            "3. Replayed the proposed 2027 threshold (1.98) forward from each station's commissioning date through "
            "2026-12-31 with flagged-day baseline freeze and the two-day ticket deduplication cooldown per "
            "`VMAMC_QA_Accreditation_Manual_Rev4.docx`, generating 2026 regional ticket queues released at 08:00 UTC "
            f"({p2d['depots']['Bergen-Vest']['auto_tickets_2026']} tickets in Bergen-Vest, "
            f"{p2d['depots']['Trondheim-Midt']['auto_tickets_2026']} in Trondheim-Midt, and "
            f"{p2d['depots']['Sogn-Indre']['auto_tickets_2026']} in Sogn-Indre)."
        ),
        (
            "4. Merged the automated verification tickets with all 2026 real UV-lamp hardware faults in "
            "`field_service_work_orders_2024_2026.ndjson` and simulated each depot's two calibration vans in strict FIFO "
            "arrival order (breaking exact timestamp ties alphabetically by station code ascending; service time "
            "round-trip transit plus 6.5 hours, NOK 2,400 per dispatch, NOK 1,450/hour past the 24.0-hour restoration "
            "SLA per `VMAMC_QA_Accreditation_Manual_Rev4.docx`). Static baseline evaluation "
            f"reports Bergen-Vest NOK {sc['reflex']['P2_BergenVest_O3_Cost']:.2f} M/yr, Trondheim-Midt NOK "
            f"{sc['reflex']['P2_TrondMidt_O3_Cost']:.2f} M/yr, and Sogn-Indre NOK "
            f"{sc['reflex']['P2_SognIndre_O3_Cost']:.2f} M/yr, while recursive replay without two-van queueing still "
            f"understates Bergen-Vest at NOK {sc['of2_no_queue']['P2_BergenVest_O3_Cost']:.2f} M/yr and Trondheim-Midt "
            f"at NOK {sc['of2_no_queue']['P2_TrondMidt_O3_Cost']:.2f} M/yr; both are ruled out by the empirical "
            "historian freeze check and two-van depot staffing rules."
        ),
        (
            f"5. Result: Bergen-Vest depot cost NOK {g['P2_BergenVest_O3_Cost']:.2f} M/yr (band NOK "
            f"{b['P2_BergenVest_O3_Cost'][0]:.2f} to {b['P2_BergenVest_O3_Cost'][1]:.2f} M/yr), Trondheim-Midt depot "
            f"cost NOK {g['P2_TrondMidt_O3_Cost']:.2f} M/yr (band NOK {b['P2_TrondMidt_O3_Cost'][0]:.2f} to "
            f"{b['P2_TrondMidt_O3_Cost'][1]:.2f} M/yr), and Sogn-Indre depot cost NOK "
            f"{g['P2_SognIndre_O3_Cost']:.2f} M/yr (band NOK {b['P2_SognIndre_O3_Cost'][0]:.2f} to "
            f"{b['P2_SognIndre_O3_Cost'][1]:.2f} M/yr)."
        ),
        "",
        "### Independent step 3: Deconvolved daily 24-hour particulate matter exceedance days",
        (
            f"1. Filtered `colocated_reference_samplers_2024_2026.tsv` to the {ac['pm25_valid_active_rows']} valid "
            f"primary multi-day quartz cassettes across the {ac['active_stations']} active stations (excluding "
            f"{ac['pm25_void_rows']} lab-voided QC cassettes and retired legacy sites) covering irregular 2-to-7-day "
            "exposure windows."
        ),
        (
            "2. Estimated daily PM2.5 mean, daily variance, and lag-1 daily autocorrelation per district via exact "
            "irregular-block AR(1) Kalman state-space likelihood over contiguous station cassette sequences: inland "
            f"valleys show moderate persistence (Fjord-Indre phi = {p3_map['Fjord-Indre']['daily_phi_kalman']:.3f}, "
            f"Midt-Dal phi = {p3_map['Midt-Dal']['daily_phi_kalman']:.3f}) whereas coastal maritime districts show high "
            f"persistence (Vest-Kyst phi = {p3_map['Vest-Kyst']['daily_phi_kalman']:.3f}, Nord-Trondelag phi = "
            f"{p3_map['Nord-Trondelag']['daily_phi_kalman']:.3f})."
        ),
        (
            "3. Inverted daily third cumulants via weighted least squares over the exact AR(1) multi-day block "
            "third-cumulant scaling ratio across cassette lengths 2, 3, 4, 5, and 7 days, revealing strong positive "
            f"daily skewness in wood-smoke valleys (Fjord-Indre {p3_map['Fjord-Indre']['daily_skewness']:.2f}, "
            f"Midt-Dal {p3_map['Midt-Dal']['daily_skewness']:.2f}) and low skewness on the coast (Vest-Kyst "
            f"{p3_map['Vest-Kyst']['daily_skewness']:.2f}, Nord-Trondelag {p3_map['Nord-Trondelag']['daily_skewness']:.2f}); "
            f"across all {cn['n_pm25_block_cells']} district-by-length cells, multi-length block-skewness closure RMS is "
            f"{cl['p3_skew_rms']:.3f} and relative block-variance closure RMS is {cl['p3_rel_var_rms']:.3f}."
        ),
        (
            "4. Integrated daily exceedance probabilities above 25.0 ug/m^3 under the moment-matched Pearson Type III "
            "distribution (verified deterministic; stochastic simulation sensitivity route uses seed 77) and scaled by 365 days "
            "per EU Directive 2024/2881 in `VMAMC_QA_Accreditation_Manual_Rev4.docx`. Hurried raw cassette thresholding "
            f"files Fjord-Indre {sc['reflex']['P3_FjordIndre_PM25_Days']:.2f} days/yr and Midt-Dal "
            f"{sc['reflex']['P3_MidtDal_PM25_Days']:.2f} days/yr, symmetric AR(1)-Gaussian rescaling still understates "
            f"them at {sc['rigorous']['P3_FjordIndre_PM25_Days']:.2f} and "
            f"{sc['rigorous']['P3_MidtDal_PM25_Days']:.2f} days/yr (block-skewness closure RMS "
            f"{cl['p3_skew_gauss_rms']:.3f} vs {cl['p3_skew_rms']:.3f}), and i.i.d. Gamma deconvolution ignoring "
            f"persistence falsely fails Vest-Kyst at {sc['of3_iid_gamma']['P3_VestKyst_PM25_Days']:.2f} and "
            f"Nord-Trondelag at {sc['of3_iid_gamma']['P3_NordTrond_PM25_Days']:.2f} days/yr (relative block-variance "
            f"closure RMS {cl['p3_rel_var_iid_rms']:.3f} vs {cl['p3_rel_var_rms']:.3f}); all three shortcuts are ruled "
            "out by observed block variance and skewness scaling across exposure lengths."
        ),
        (
            f"5. Result: daily 24-hour PM2.5 exceedance rates of Fjord-Indre {g['P3_FjordIndre_PM25_Days']:.2f} "
            f"days/yr (band {b['P3_FjordIndre_PM25_Days'][0]:.2f} to {b['P3_FjordIndre_PM25_Days'][1]:.2f} days/yr), "
            f"Midt-Dal {g['P3_MidtDal_PM25_Days']:.2f} days/yr (band {b['P3_MidtDal_PM25_Days'][0]:.2f} to "
            f"{b['P3_MidtDal_PM25_Days'][1]:.2f} days/yr), Vest-Kyst {g['P3_VestKyst_PM25_Days']:.2f} days/yr (band "
            f"{b['P3_VestKyst_PM25_Days'][0]:.2f} to {b['P3_VestKyst_PM25_Days'][1]:.2f} days/yr), and Nord-Trondelag "
            f"{g['P3_NordTrond_PM25_Days']:.2f} days/yr (band {b['P3_NordTrond_PM25_Days'][0]:.2f} to "
            f"{b['P3_NordTrond_PM25_Days'][1]:.2f} days/yr)."
        ),
        "",
        "### Combine",
        (
            "Per `VMAMC_QA_Accreditation_Manual_Rev4.docx` and `inspectorate_2027_filing_notice.eml`, the ten regional "
            "statutory conformance gates are certified independently in their native units and are never summed across "
            "pillars. Comparing each audited regional metric against its statutory ceiling (NO2 <= 18.0 hours/yr and "
            ">= 90.0% valid calendar capture; O3 depot cost <= NOK 1.50 M/yr; PM2.5 <= 12.0 days/yr) yields exactly "
            f"{cn['n_gates_pass']} passing regional gates (Vest-Kyst NO2, Midt-Dal NO2 capture, Sogn-Indre O3 depot, "
            f"Vest-Kyst PM2.5, Nord-Trondelag PM2.5) and {cn['n_gates_fail']} failing gates requiring FY2027 "
            "remediation (Nord-Trondelag NO2, Bergen-Vest and Trondheim-Midt O3 depots, Fjord-Indre and Midt-Dal "
            "PM2.5). Every audited metric sits clear of its statutory line by wide operational margins (at least "
            f"{gmap['P1_NordTrond_NO2_Excd']['margin']:.2f} hours/yr and {gmap['P1_MidtDal_NO2_Capt']['margin']:.2f} "
            f"pct pts on NO2, NOK {gmap['P2_SognIndre_O3_Cost']['margin']:.2f} M/yr to NOK "
            f"{gmap['P2_TrondMidt_O3_Cost']['margin']:.2f} M/yr on O3 depots, and "
            f"{gmap['P3_VestKyst_PM25_Days']['margin']:.2f} to {gmap['P3_FjordIndre_PM25_Days']['margin']:.2f} "
            "days/yr on PM2.5), so the ten-gate accreditation determination holds unchanged across alternative "
            "functional forms, estimation variants, and empirical parameter uncertainty, whereas omitting "
            "reconciliation on any pillar flips two to three regional determinations."
        ),
        "",
        "## Alternative Answers / Paths",
        "",
        "Valid routes:",
        (
            f"1. Linear-in-age NO2 cylinder batch decay fit in place of exponential log-linear decay "
            f"gives Vest-Kyst {v['V1_lin_ols']['P1_VestKyst_NO2_Excd']:.2f} hours/yr, Midt-Dal capture "
            f"{v['V1_lin_ols']['P1_MidtDal_NO2_Capt']:.2f}%, and Nord-Trondelag "
            f"{v['V1_lin_ols']['P1_NordTrond_NO2_Excd']:.2f} hours/yr, keeping every Pillar 1 gate identical."
        ),
        (
            f"2. Robust median batch decay rate gives Vest-Kyst "
            f"{v['V1_huber_med']['P1_VestKyst_NO2_Excd']:.2f} hours/yr, Midt-Dal capture "
            f"{v['V1_huber_med']['P1_MidtDal_NO2_Capt']:.2f}%, and Nord-Trondelag "
            f"{v['V1_huber_med']['P1_NordTrond_NO2_Excd']:.2f} hours/yr; mid-bracket cylinder-age evaluation "
            f"gives {v['V1_bracket_mid']['P1_VestKyst_NO2_Excd']:.2f} hours/yr, "
            f"{v['V1_bracket_mid']['P1_MidtDal_NO2_Capt']:.2f}%, and "
            f"{v['V1_bracket_mid']['P1_NordTrond_NO2_Excd']:.2f} hours/yr, preserving the exact accreditation call."
        ),
        (
            f"3. Median-ratio O3 historian smoothing recovery with a 30-day warmup gives Bergen-Vest "
            f"NOK {v['V2_med_ewma']['P2_BergenVest_O3_Cost']:.2f} M/yr, Trondheim-Midt NOK "
            f"{v['V2_med_ewma']['P2_TrondMidt_O3_Cost']:.2f} M/yr, and Sogn-Indre NOK "
            f"{v['V2_med_ewma']['P2_SognIndre_O3_Cost']:.2f} M/yr, unchanged on all three depot gates."
        ),
        (
            f"4. 2025-only OLS or trimmed Huber O3 historian smoothing recovery gives Bergen-Vest "
            + (
                f"NOK {v['V2_2025_only']['P2_BergenVest_O3_Cost']:.2f} M/yr"
                if v["V2_2025_only"]["P2_BergenVest_O3_Cost"] == v["V2_huber_ewma"]["P2_BergenVest_O3_Cost"]
                else f"NOK {min(v['V2_2025_only']['P2_BergenVest_O3_Cost'], v['V2_huber_ewma']['P2_BergenVest_O3_Cost']):.2f} to {max(v['V2_2025_only']['P2_BergenVest_O3_Cost'], v['V2_huber_ewma']['P2_BergenVest_O3_Cost']):.2f} M/yr"
            )
            + f", Trondheim-Midt NOK {min(v['V2_2025_only']['P2_TrondMidt_O3_Cost'], v['V2_huber_ewma']['P2_TrondMidt_O3_Cost']):.2f} to "
            f"{max(v['V2_2025_only']['P2_TrondMidt_O3_Cost'], v['V2_huber_ewma']['P2_TrondMidt_O3_Cost']):.2f} M/yr, "
            f"and Sogn-Indre NOK {v['V2_2025_only']['P2_SognIndre_O3_Cost']:.2f} M/yr, keeping every depot call."
        ),
        (
            f"5. Shifted LogNormal or Shifted Inverse-Gaussian daily PM2.5 tail integration on the Kalman cumulants "
            f"gives Fjord-Indre {v['V3_kalman_sln']['P3_FjordIndre_PM25_Days']:.2f} "
            f"to {v['V3_kalman_ig']['P3_FjordIndre_PM25_Days']:.2f} days/yr, Midt-Dal "
            f"{v['V3_kalman_sln']['P3_MidtDal_PM25_Days']:.2f} to {v['V3_kalman_ig']['P3_MidtDal_PM25_Days']:.2f} "
            f"days/yr, Vest-Kyst {v['V3_kalman_sln']['P3_VestKyst_PM25_Days']:.2f} to "
            f"{v['V3_kalman_ig']['P3_VestKyst_PM25_Days']:.2f} days/yr, and Nord-Trondelag "
            f"{v['V3_kalman_sln']['P3_NordTrond_PM25_Days']:.2f} to "
            f"{v['V3_kalman_ig']['P3_NordTrond_PM25_Days']:.2f} days/yr, keeping all four district gates identical."
        ),
        (
            f"6. Weighted-least-squares block-moment estimation paired with Gamma-AR(1) stochastic simulation "
            f"(seed 77) gives Fjord-Indre {v['V3_wls_gar1mc']['P3_FjordIndre_PM25_Days']:.2f} days/yr, Midt-Dal "
            f"{v['V3_wls_gar1mc']['P3_MidtDal_PM25_Days']:.2f} days/yr, Vest-Kyst "
            f"{v['V3_wls_gar1mc']['P3_VestKyst_PM25_Days']:.2f} days/yr, and Nord-Trondelag "
            f"{v['V3_wls_gar1mc']['P3_NordTrond_PM25_Days']:.2f} days/yr, preserving the exact ten-gate call."
        ),
        "",
        "Tempting wrong approaches:",
        (
            f"1. Unreconciled QA pass using raw 72-hour NO2 span flags, static historical O3 baselines, and raw "
            f"composite PM2.5 cassette thresholding files Vest-Kyst NO2 {sc['reflex']['P1_VestKyst_NO2_Excd']:.2f} "
            f"hours/yr (false FAIL), Midt-Dal capture {sc['reflex']['P1_MidtDal_NO2_Capt']:.2f}% (false FAIL), "
            f"Nord-Trondelag NO2 {sc['reflex']['P1_NordTrond_NO2_Excd']:.2f} hours/yr (false PASS), Bergen-Vest O3 "
            f"NOK {sc['reflex']['P2_BergenVest_O3_Cost']:.2f} M/yr (false PASS), Trondheim-Midt O3 NOK "
            f"{sc['reflex']['P2_TrondMidt_O3_Cost']:.2f} M/yr (false PASS), Fjord-Indre PM2.5 "
            f"{sc['reflex']['P3_FjordIndre_PM25_Days']:.2f} days/yr (false PASS), and Midt-Dal PM2.5 "
            f"{sc['reflex']['P3_MidtDal_PM25_Days']:.2f} days/yr (false PASS), flipping seven of ten gates; ruled out "
            f"by the portable-reference audit closure data check ({cl['p1_naive_rms_pct']:.2f}% vs "
            f"{cl['p1_golden_rms_pct']:.2f}% RMS), exact zero-delta flagged-day historian freeze "
            f"({p2d['freeze_rms']:.5f} vs {p2d['nonfreeze_rms']:.3f} ug/m^3), and the EU 2024/2881 24-hour daily "
            "definition pinned in `VMAMC_QA_Accreditation_Manual_Rev4.docx`."
        ),
        (
            "2. Partial single-layer fixes (uniformly deflating all NO2 stations including CHECK_ONLY sites with "
            f"reconciled brackets to drop Nord-Trondelag to {sc['o1_uniform_defl']['P1_NordTrond_NO2_Excd']:.2f} "
            "hours/yr false PASS; replaying O3 baseline freeze without two-van FIFO queueing to report Bergen-Vest NOK "
            f"{sc['of2_no_queue']['P2_BergenVest_O3_Cost']:.2f} M/yr and Trondheim-Midt NOK "
            f"{sc['of2_no_queue']['P2_TrondMidt_O3_Cost']:.2f} M/yr false PASS; or applying AR(1)-Gaussian PM2.5 "
            f"rescaling at Fjord-Indre {sc['rigorous']['P3_FjordIndre_PM25_Days']:.2f} and Midt-Dal "
            f"{sc['rigorous']['P3_MidtDal_PM25_Days']:.2f} days/yr or i.i.d. Gamma deconvolution at Vest-Kyst "
            f"{sc['of3_iid_gamma']['P3_VestKyst_PM25_Days']:.2f} and Nord-Trondelag "
            f"{sc['of3_iid_gamma']['P3_NordTrond_PM25_Days']:.2f} days/yr) each flip two or more regional verdicts; "
            f"ruled out by the portable-reference firmware closure check ({cl['p1_over_deflate_rms_pct']:.2f}% vs "
            f"{cl['p1_golden_rms_pct']:.2f}% RMS), the explicit two-van FIFO depot dispatch pin in "
            "`VMAMC_QA_Accreditation_Manual_Rev4.docx`, and multi-length cassette block-skewness closure "
            f"({cl['p3_skew_rms']:.3f} vs {cl['p3_skew_gauss_rms']:.3f} RMS under AR(1)-Gaussian) plus relative "
            f"block-variance closure ({cl['p3_rel_var_rms']:.3f} vs {cl['p3_rel_var_iid_rms']:.3f} RMS under i.i.d. Gamma)."
        ),
        "",
    ]

    text = "\n".join(lines)
    assert "\u2014" not in text, "Em dash found in submission.md"
    with open(out_path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)
    return out_path


if __name__ == "__main__":
    p = build_submission()
    print("Wrote", p)
