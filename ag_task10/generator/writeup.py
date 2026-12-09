#!/usr/bin/env python3
"""Emit ag_task10/submission.md strictly from figures.json in the 2026-12-07 approved house style.

Rules enforced by construction:
- Zero markdown tables anywhere in submission.md.
- Figure-free 2-sentence Final Recommendation naming call and rejected shortcuts only.
- Supplementary Questions grouped under ### wisla_2027_fleet_capacity_allocation.xlsx with 3 single-step asks.
- Step-by-Step: Independent step 1, Independent step 2, Independent step 3 (zero cross-step references
  and zero R1/R2/R3 tokens inside steps), each ending on a Result: line, followed by Combine.
- Alternative Answers / Paths: 6 valid blind routes + 2 tempting wrong approaches on plain numbered lines.
- No Critical Components, zero em/en dashes; emits '## How is each model stumped?' directly after Final
  Recommendation once runs/run1.md is saved, asserting every quote verbatim against runs/run1.md.
"""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
FIGURES_PATH = os.path.join(HERE, "figures.json")
SUB_PATH = os.path.join(TASK_DIR, "submission.md")
RUN1_PATH = os.path.join(TASK_DIR, "runs", "run1.md")


def _norm(s):
    return re.sub(r"\s+", " ", s.replace("\u2019", "'").replace("\u2018", "'")).strip()


def _stump_block(fig):
    """Build '## How is each model stumped?' from figures.json and verified quotes in runs/run1.md."""
    if not os.path.exists(RUN1_PATH):
        return ""
    run1_norm = _norm(open(RUN1_PATH, encoding="utf-8").read())

    books = fig["books"]
    fp = fig["fitted_params"]
    fal = fig["falsification"]
    ctrl = fig["controls"]

    quotes = [
        "selecting post-2024 factors for ages 0-1 and 1-2 (AY24-25 for 0-1, AY24 for 1-2) and the 2019-2023 factor for 2-3 because no post-2024 year reaches age 3.",
        "for SLAS-HAUL, year-0 closure moved from 35.3047% historically to 76.3687% post-2024 while FTE went 19 to 31",
        "MAZO-DIST moved the opposite way, 55.5556% to 23.9579%, FTE 25 to 13",
        "Pooled renewed-fleet factors: large 5+ 0.953601 (94,577 units, -4,388.267 EVY), small 2-4 0.976065 (13,602, -325.560), single 1.000000.",
        "Expected retained EVY = roster units x P(renew | filed 2027 change) x segment factor, computed per roster segment and summed",
        "pooled midterm factors across 2021-2026; book-specific factors differ by only about 1 percentage point and do not change RoAC decisions.",
    ]
    for q in quotes:
        assert _norm(q) in run1_norm, f"Stump quote not found verbatim in {RUN1_PATH}: {q!r}"

    slas = books["SLAS-HAUL"]
    mazo = books["MAZO-DIST"]
    doln = books["DOLN-CONS"]
    wiel = books["WIEL-AGRI"]
    malo = books["MALO-COLD"]
    pomo = books["POMO-PORT"]
    lodz = books["LODZ-TRAN"]

    return f"""
## How is each model stumped?

### Independent step 1: Projected 2027 ultimate gross indemnity loss cost per earned vehicle-year

**Where it fails.** Response 1 missed Independent step 1 by staying inside a calendar-lag case-incurred Chain-Ladder framework rather than developing immature accident years on operational disposal time. After observing the 2024-2026 operational break, Response 1 bridged immature cohorts by "{quotes[0]}" That hybrid calendar-lag factor choice pushed `SLAS-HAUL` up to 3,634.29 PLN/EVY (versus golden {slas['s1_ult_lc_pln']:,.2f}, band {slas['s1_band'][0]:,.2f} to {slas['s1_band'][1]:,.2f}), pulled `MAZO-DIST` down to 4,341.87 PLN/EVY (versus golden {mazo['s1_ult_lc_pln']:,.2f}, band {mazo['s1_band'][0]:,.2f} to {mazo['s1_band'][1]:,.2f}, a -26.0% miss), and pulled `DOLN-CONS` down to 4,022.81 PLN/EVY (versus golden {doln['s1_ult_lc_pln']:,.2f}, band {doln['s1_band'][0]:,.2f} to {doln['s1_band'][1]:,.2f}). Understating `MAZO-DIST` by 1,524.04 PLN/EVY turned an unprofitable {mazo['roac_2027_pct']:+.2f}% RoAC book into a false #3 admission at +29.19% RoAC.

**Why it's fair.** Every piece of evidence sits across the raw operational ledgers and operates uniformly across all seven regional books rather than in any planted row. Comparing closed-claim counts, paid losses, and open case reserves in `claim_lifecycle_transactions_2019_2026.csv` against `claims_office_staffing_2019_2026.csv` and `historical_earned_exposure_2019_2026.csv` shows that mature 2019-2023 cohorts across every book follow one universal convex payout curve `G(c) = c^gamma` (`gamma = {fp['s1']['gamma_op']:.4f}`) because smaller claims close first, while 2024-2026 staffing shifts caused opposing disposal-speed and reserve-adequacy breaks in Katowice (`SLAS-HAUL` age-0 closure jumped from 35.3% to 76.4%, FTE 19 to 31) and Warsaw (`MAZO-DIST` age-0 closure fell from 55.6% to 24.0%, FTE 25 to 13). Response 1 itself documented both shifts ("{quotes[1]}" and "{quotes[2]}"), confirming the evidence is directly observable to a careful analyst reading the files as written.

**Why it takes reasoning.** Recognizing the 2024 regime shift is not enough, because both obvious repairs still fail. Switching from Paid Chain-Ladder to Response 1's post-2024 Incurred Chain-Ladder with historical `f2-3` still files `MAZO-DIST` at 4,341.87 and `SLAS-HAUL` at 3,634.29, directly refuted by the raw age-2 reserve runoff: in `MAZO-DIST` AY 2024 at 2026-12-31, 235 claims (29.94%, versus 7.71% historically) remain open carrying only 30,567 PLN per open claim after 191 claims closed in 2025-2026 at 48,819 PLN each, and applying Response 1's rule out-of-time across 2025-2026 misses `MAZO-DIST` AY 2024 age 1-2 by -816.9 PLN/EVY (overall MAE 163.79 PLN/EVY versus {fal['f1_mae_pln_evy']['golden']:.2f} PLN/EVY operational-time F1 MAE). Similarly, adjusting for disposal speed via linear closed-claim completion (`CumPaid / c`, ignoring severity convexity) still files `SLAS-HAUL` at 3,048.08 and `MAZO-DIST` at 3,015.18 (F1 MAE {fal['f1_mae_pln_evy']['ofs']:.2f} PLN/EVY). Landing Step 1 requires fitting the nonlinear mature operational-time payout curve `G(c)` (or Berquist-Sherman adequacy-adjusted open case reserves) so `MAZO-DIST`'s 70.06%-closed age-2 cohort is developed at its observed closure fraction without extrapolating pre-shift calendar factors.

### Independent step 2: Projected 2027 retained earned vehicle-years under filed tariff revisions

**Where it fails.** Response 1 missed Independent step 2 by pooling mid-term vehicle endorsements into a single rate-invariant constant per fleet segment instead of modeling rate-responsive intensive-margin vehicle additions and removals. After fitting segment renewal logits and pro-rating all {ctrl['clean_endorsement_rows']:,} mid-term endorsements, Response 1 applied "{quotes[3]}" via "{quotes[4]}". That shortcut understated `WIEL-AGRI` (-12.0% tariff cut) at 5,858.45 EVY (versus golden {wiel['s2_evy_2027']:,.2f}, band {wiel['s2_band'][0]:,.2f} to {wiel['s2_band'][1]:,.2f}, -19.4%), overstated `DOLN-CONS` (+16.0% tariff hike) at 5,803.96 EVY (versus golden {doln['s2_evy_2027']:,.2f}, band {doln['s2_band'][0]:,.2f} to {doln['s2_band'][1]:,.2f}, +28.0%), and missed both `MALO-COLD` (5,722.11 versus golden {malo['s2_evy_2027']:,.2f}) and `POMO-PORT` (5,310.44 versus golden {pomo['s2_evy_2027']:,.2f}).

**Why it's fair.** The governing standard (`WTI_2027_Capital_Allocation_Standard.pdf` Section 1.2(b)) defines retained 2027 EVY under the approved tariff revisions as incorporating both annual policy renewal and in-term fleet exposure adjustments, and the operational charter (`WTI_Underwriting_Charter_2026.pdf` Section 2.2) explains that multi-unit fleets add or remove scheduled vehicles mid-term whereas single-vehicle operators cannot. Joining `policy_renewal_panel_2021_2026.csv` to `midterm_endorsement_ledger_2021_2026.csv` and `expiring_fleet_roster_2026.csv` reveals across all seven books and all six years that renewing `LARGE_FLEET_5_PLUS` policies expand mid-term to 1.1537 EVY/unit (+15.37%) when offered [-12%, -8%) rate cuts and shrink to 0.7266 EVY/unit (-27.34%) when offered [+14%, +19%] hikes (a 42.71 percentage-point swing), `SMALL_FLEET_2_4` swings from 1.0837 to 0.8422, and `SINGLE_UNIT` stays identically 1.0000. Meanwhile, 96.1% of `WIEL-AGRI` units and 96.0% of `DOLN-CONS` units sit in `LARGE_FLEET_5_PLUS`, compared with 46.4% `SINGLE_UNIT` in `MALO-COLD`.

**Why it takes reasoning.** Including the endorsement ledger is not enough, because checking unconditional book averages hides the rate response. Response 1 checked book-level pooling and wrote "{quotes[5]}" Because historical 2021-2026 rate offers averaged +3.13% to +4.06% in every book, unconditional book averages all collapsed to 0.9405 to 0.9595, masking the intensive slope; on held-out 2025-2026 `LARGE_FLEET_5_PLUS` policies stratified by rate-change quartiles, Response 1's flat factor suffers an out-of-time MAE of 0.1110 (8.22x golden {fal['f2_mae_evy_ratio']['golden']:.4f}), missing the bottom rate quartile by -0.1738 and the top quartile by +0.1805 (and correcting Response 1's minor all-units denominator slip to renewed units leaves MAE at 0.1111, `WIEL-AGRI` at 5,830.64, and `DOLN-CONS` at 5,776.38, rescuing zero books). Even fitting an un-interacted linear rate slope across all renewers still misses `WIEL-AGRI` (6,873.75), `DOLN-CONS` (5,253.13), and `MALO-COLD` (6,411.48), and linear multi-unit regression without fleet-size scaling and steep-hike convexity still misses `DOLN-CONS` (4,897.31). Landing Step 2 requires separating extensive renewal from mid-term intensive adjustment and jointly modeling the nonlinear interaction between offered rate change and fleet size on policy-level expiring units.

Evaluated strictly on Response 1 (single-response mode: the platform produced Response 1 only), Response 1 made Independent step 3 (competing-risks Aalen-Johansen CIF at 1,096 days, landing all seven books in band including `LODZ-TRAN` 818.12 versus golden {lodz['s3_subrog_pln']:,.2f} and `MALO-COLD` 1,377.42 versus golden {malo['s3_subrog_pln']:,.2f}) and missed two independent hard steps, Independent step 1 and Independent step 2, pulling its committed call off the golden #1 `SLAS-HAUL`, #2 `POMO-PORT`, #3 `WIEL-AGRI` slate (PLN {fig['capital_deployed_pln_m']:.1f}M deployed) to #1 `SLAS-HAUL`, #2 `POMO-PORT`, #3 `MAZO-DIST` (PLN 57.7M deployed, deferring `WIEL-AGRI` at #6). Independent step rebuilds confirm zero cross-step leakage: Response 1's Step 1 alone flips the golden slate to `POMO-PORT`, `SLAS-HAUL`, `MAZO-DIST`; Response 1's Step 2 alone flips the golden slate to `SLAS-HAUL`, `POMO-PORT`, `DOLN-CONS`; and Response 1's Step 3 alone preserves the exact golden slate. Both misses are analytical method shortcuts rather than misreads or planted details.
"""


def write_submission():
    with open(FIGURES_PATH, encoding="utf-8") as f:
        fig = json.load(f)

    order = fig["rank_order"]
    books = fig["books"]
    ctrl = fig["controls"]
    fp = fig["fitted_params"]
    fal = fig["falsification"]
    routes = fig["routes"]
    vars_m = fig["variants"]
    ad_list = fig["admitted_slate"]
    def_list = fig["deferred_books"]
    letters = "abcdefg"

    def _s1_lines():
        return "\n".join(
            f"   {ch}. {b} ({books[b]['book_name']}): {books[b]['s1_ult_lc_pln']:,.2f} PLN per EVY "
            f"(band {books[b]['s1_band'][0]:,.2f} to {books[b]['s1_band'][1]:,.2f})."
            for ch, b in zip(letters, order)
        )

    def _s2_lines():
        return "\n".join(
            f"   {ch}. {b} ({books[b]['book_name']}): {books[b]['s2_evy_2027']:,.2f} EVY "
            f"(band {books[b]['s2_band'][0]:,.2f} to {books[b]['s2_band'][1]:,.2f})."
            for ch, b in zip(letters, order)
        )

    def _s3_lines():
        return "\n".join(
            f"   {ch}. {b} ({books[b]['book_name']}): {books[b]['s3_subrog_pln']:,.2f} PLN per EVY "
            f"(band {books[b]['s3_band'][0]:,.2f} to {books[b]['s3_band'][1]:,.2f})."
            for ch, b in zip(letters, order)
        )

    s1p = fp["s1"]
    s2p = fp["s2"]
    s3p = fp["s3"]

    v_adj = vars_m["V_S1_adequacy_adj_incurred"]
    v_int = vars_m["V_S1_piecewise_interp"]
    v_1st = vars_m["V_S2_1step_wls"]
    v_b2d = vars_m["V_S2_bin2d_nonparam"]
    v_aje = vars_m["V_S3_aj_exact"]
    v_gam = vars_m["V_S3_gamma_cs"]
    v_j1 = vars_m["V_J1_adjInc_1step_ajExact"]

    r_rig = routes["rigorous"]
    r_inc = routes["inc_cl_only"]
    r_dir = routes["direct"]

    stump_section = _stump_block(fig)

    text = f"""## Tags

**Domain:** Actuarial Science & Insurance, pricing ratemaking and credibility.
**Analytical objective:** Opportunity Sizing / Decision.

## Final Recommendation

Admit three Polish regional commercial fleet books to the 2027 growth capacity slate in strict priority order: SLAS-HAUL first, POMO-PORT second, and WIEL-AGRI third, while deferring MALO-COLD, LODZ-TRAN, DOLN-CONS, and MAZO-DIST outside the group economic capital cap. Relying on calendar-lag Paid or Incurred Chain-Ladder triangles, extensive-only policy retention models, or single-event Kaplan-Meier and closed-case subrogation ratios misranks the regional books and admits lower-return portfolios under the binding capital cap.
{stump_section}
## Supplementary Questions

### wisla_2027_fleet_capacity_allocation.xlsx

Seven linked sheets (`00_Executive_Slate`, `01_Inputs_And_Scope`, `02_Step1_Disposal_Dev`, `03_Step2_Fleet_Exposure`, `04_Step3_Subrogation_CIF`, `05_Variant_Sensitivity`, `06_Falsification_And_Notes`) ordered by priority rank with live Excel formulas connecting approved 2027 tariff and capital inputs, operational-time ultimate loss costs, two-part retained earned vehicle-years, competing-risks subrogation offsets, net underwriting margins, Return on Allocated Capital, sequential admission status, and deployed economic capital headroom; combined 2027 RoAC figures and capital reconciliation appear in Combine below and on `00_Executive_Slate`, while the three numbered asks below report each independent step's figures separately.

1. Projected 2027 ultimate gross indemnity loss cost per earned vehicle-year (PLN/EVY) by regional book:
{_s1_lines()}

2. Projected 2027 retained earned vehicle-years (EVY) under the filed 2027 tariff revisions by regional book:
{_s2_lines()}

3. Projected 2027 ultimate third-party subrogation recovery offset per earned vehicle-year (PLN/EVY) by regional book:
{_s3_lines()}

## Step-by-Step

### Independent step 1: Projected 2027 ultimate gross indemnity loss cost per earned vehicle-year

1. Conformed `claim_lifecycle_transactions_2019_2026.csv` ({ctrl['claim_dups_dropped']} exact duplicate replay rows dropped, {ctrl['clean_claim_rows']:,} clean incremental payment, reserve-revision, and closure entries), mapped the seven Q1-2024 legacy numeric regional book codes via `regional_book_crosswalk.csv`, reconciled annual paid and reported incurred sums against `quarterly_underwriting_summary_2019_2026.xlsx`, and joined annual earned vehicle-years from `historical_earned_exposure_2019_2026.csv`.
2. Assembled accident-year 2019 through 2026 development triangles by paid loss, open case reserves, reported claim count, and closed claim count, documenting opposing 2024-2026 operational shifts corroborated by `claims_office_staffing_2019_2026.csv`: `SLAS-HAUL` accelerated first-year claim disposal while strengthening open case reserves, whereas `MAZO-DIST` accumulated an adjuster backlog with weakened open case reserves.
3. Rejected standard calendar-lag Paid Chain-Ladder (`SLAS-HAUL` {books['SLAS-HAUL']['s1_paid_cl_pln']:,.2f}, `MAZO-DIST` {books['MAZO-DIST']['s1_paid_cl_pln']:,.2f} PLN/EVY), Incurred Chain-Ladder (`SLAS-HAUL` {books['SLAS-HAUL']['s1_inc_cl_pln']:,.2f}, `MAZO-DIST` {books['MAZO-DIST']['s1_inc_cl_pln']:,.2f}), and raw reported incurred (`SLAS-HAUL` {books['SLAS-HAUL']['s1_direct_pln']:,.2f}, `MAZO-DIST` {books['MAZO-DIST']['s1_direct_pln']:,.2f}) because calendar-lag factors break when settlement speed and reserve adequacy shift simultaneously.
4. Fitted the universal Berquist-Sherman operational-time cumulative payout curve `G(c) = c^gamma` on mature accident years 2019 through 2023 across all seven books (`gamma = {s1p['gamma_op']:.4f}`, reflecting smaller claims closing first), validated out-of-time on 2025-to-2026 incremental paid development across accident years 2024 and 2025 (MAE {fal['f1_mae_pln_evy']['golden']:.2f} PLN/EVY vs {fal['f1_mae_pln_evy']['rigorous']:.2f} Paid CL, {fal['f1_mae_pln_evy']['ofs']:.2f} linear closed-claim completion, and {fal['f1_mae_pln_evy']['direct']:.2f} zero-development raw incurred), and developed the post-2024 unified underwriting book (accident years 2024 through 2026) per `WTI_2027_Capital_Allocation_Standard.pdf` Section 1.2(a) (equal-weighted AYs, AY 2025-2026, AY 2024-2025, log-OLS, L1/LAD, quadratic polynomial, Beta CDF, piecewise-linear interpolation, quadratic-log, and adequacy-adjusted Incurred development all sit inside every band).
5. Result: Projected 2027 ultimate indemnity loss cost per EVY is `SLAS-HAUL` {books['SLAS-HAUL']['s1_ult_lc_pln']:,.2f} (band {books['SLAS-HAUL']['s1_band'][0]:,.2f} to {books['SLAS-HAUL']['s1_band'][1]:,.2f}), `WIEL-AGRI` {books['WIEL-AGRI']['s1_ult_lc_pln']:,.2f} ({books['WIEL-AGRI']['s1_band'][0]:,.2f} to {books['WIEL-AGRI']['s1_band'][1]:,.2f}), `MALO-COLD` {books['MALO-COLD']['s1_ult_lc_pln']:,.2f} ({books['MALO-COLD']['s1_band'][0]:,.2f} to {books['MALO-COLD']['s1_band'][1]:,.2f}), `LODZ-TRAN` {books['LODZ-TRAN']['s1_ult_lc_pln']:,.2f} ({books['LODZ-TRAN']['s1_band'][0]:,.2f} to {books['LODZ-TRAN']['s1_band'][1]:,.2f}), `POMO-PORT` {books['POMO-PORT']['s1_ult_lc_pln']:,.2f} ({books['POMO-PORT']['s1_band'][0]:,.2f} to {books['POMO-PORT']['s1_band'][1]:,.2f}), `DOLN-CONS` {books['DOLN-CONS']['s1_ult_lc_pln']:,.2f} ({books['DOLN-CONS']['s1_band'][0]:,.2f} to {books['DOLN-CONS']['s1_band'][1]:,.2f}), and `MAZO-DIST` {books['MAZO-DIST']['s1_ult_lc_pln']:,.2f} ({books['MAZO-DIST']['s1_band'][0]:,.2f} to {books['MAZO-DIST']['s1_band'][1]:,.2f}) PLN/EVY.

### Independent step 2: Projected 2027 retained earned vehicle-years under filed tariff revisions

1. Conformed `midterm_endorsement_ledger_2021_2026.csv` ({ctrl['endorsement_dups_dropped']} exact duplicate replay rows removed, {ctrl['clean_endorsement_rows']:,} clean mid-term `ADD_VEHICLE` and `REMOVE_VEHICLE` endorsements) and `policy_renewal_panel_2021_2026.csv` ({ctrl['renewal_panel_rows']:,} policy-year renewal offers), mapping Q1-2024 legacy book codes via `regional_book_crosswalk.csv`, and verified the {ctrl['expiring_roster_policies']:,} expiring December 2026 fleet policies in `expiring_fleet_roster_2026.csv` reconcile 1:1 to {ctrl['expiring_roster_units']:,} total expiring vehicles in `tariff_and_capital_plan_2027.xlsx` (`APPROVED_2027` rows only, dropping {ctrl['draft_filings_excluded']} superseded `DRAFT_2026` rows).
2. Pro-rated every mid-term vehicle addition and removal from its effective date through 31 December divided by policy term days per `WTI_Underwriting_Charter_2026.pdf` Section 2.2 to reconstruct each renewing policy's true annual earned vehicle-years, observing that multi-unit commercial fleets expand vehicles mid-term after tariff cuts and shed vehicles mid-term after steep hikes while single-vehicle operators cannot adjust mid-term fleet count.
3. Fitted a two-part exposure response model: an extensive policy renewal logit (`intercept = {s2p['ext_intercept']:.4f}`, `rate_change = {s2p['ext_rate_chg']:.4f}`, `log_units = {s2p['ext_log_units']:.4f}`) paired with an intensive log earned-ratio model on renewing multi-unit policies interacting rate change and quadratic hinge `max(dr - 0.04, 0)^2` with multi-unit scaling `phi(u) = (u - 1) / (u + 1.5)` (`b0 = {s2p['int_b0']:.4f}`, `b1 = {s2p['int_b1']:.4f}`, `b2 = {s2p['int_b2']:.4f}`, residual SD `{s2p['int_sd']:.4f}` with normal smearing), rejecting extensive-only logistic retention (`WIEL-AGRI` {books['WIEL-AGRI']['s2_ext_only_evy']:,.1f}, `DOLN-CONS` {books['DOLN-CONS']['s2_ext_only_evy']:,.1f} EVY) and flat 2026 volume carry-forward (`WIEL-AGRI` {books['WIEL-AGRI']['s2_direct_evy']:,.1f}, `DOLN-CONS` {books['DOLN-CONS']['s2_direct_evy']:,.1f}).
4. Validated out-of-time by training on 2021-2024 and predicting 2025-2026 held-out large multi-unit fleets (`LARGE_FLEET_5_PLUS`, 5 or more expiring vehicles) across four rate-change quartiles (MAE {fal['f2_mae_evy_ratio']['golden']:.4f} vs {fal['f2_mae_evy_ratio']['rigorous']:.4f} extensive-only logit, {fal['f2_mae_evy_ratio']['ofs']:.4f} flat book-average endorsement ratio, and {fal['f2_mae_evy_ratio']['direct']:.4f} flat carry-forward), then scored every expiring December 2026 policy under each book's approved 2027 tariff revision (no-smearing, smooth quadratic, cubic, `phi_k = 1.0/2.5`, `log(u)` interaction, discrete tier interaction, recent 2023-2026, WLS, direct Gamma NLS, 1-step total earned-ratio WLS, non-parametric 2D lookup, and fixed 365-day basis all sit inside every band).
5. Result: Projected 2027 retained earned vehicle-years are `WIEL-AGRI` {books['WIEL-AGRI']['s2_evy_2027']:,.2f} (band {books['WIEL-AGRI']['s2_band'][0]:,.2f} to {books['WIEL-AGRI']['s2_band'][1]:,.2f}), `MALO-COLD` {books['MALO-COLD']['s2_evy_2027']:,.2f} ({books['MALO-COLD']['s2_band'][0]:,.2f} to {books['MALO-COLD']['s2_band'][1]:,.2f}), `SLAS-HAUL` {books['SLAS-HAUL']['s2_evy_2027']:,.2f} ({books['SLAS-HAUL']['s2_band'][0]:,.2f} to {books['SLAS-HAUL']['s2_band'][1]:,.2f}), `LODZ-TRAN` {books['LODZ-TRAN']['s2_evy_2027']:,.2f} ({books['LODZ-TRAN']['s2_band'][0]:,.2f} to {books['LODZ-TRAN']['s2_band'][1]:,.2f}), `POMO-PORT` {books['POMO-PORT']['s2_evy_2027']:,.2f} ({books['POMO-PORT']['s2_band'][0]:,.2f} to {books['POMO-PORT']['s2_band'][1]:,.2f}), `MAZO-DIST` {books['MAZO-DIST']['s2_evy_2027']:,.2f} ({books['MAZO-DIST']['s2_band'][0]:,.2f} to {books['MAZO-DIST']['s2_band'][1]:,.2f}), and `DOLN-CONS` {books['DOLN-CONS']['s2_evy_2027']:,.2f} ({books['DOLN-CONS']['s2_band'][0]:,.2f} to {books['DOLN-CONS']['s2_band'][1]:,.2f}) EVY.

### Independent step 3: Projected 2027 third-party subrogation recovery offset per earned vehicle-year

1. Conformed all {ctrl['subrogation_case_rows']:,} third-party subrogation files in `subrogation_recovery_cases_2021_2026.csv` (mapping Q1-2024 legacy book codes via `regional_book_crosswalk.csv`), reconciled 2024-2026 subrogation claimed totals 1:1 against `historical_earned_exposure_2019_2026.csv` to derive exact subrogation claimed face per EVY (`LODZ-TRAN` {books['LODZ-TRAN']['s3_face_per_evy_pln']:,.2f}, `POMO-PORT` {books['POMO-PORT']['s3_face_per_evy_pln']:,.2f}, `MALO-COLD` {books['MALO-COLD']['s3_face_per_evy_pln']:,.2f} PLN/EVY), and confirmed the 2024-2026 Lodz regional haulage insolvency surge in `counterparty_insolvency_notices_2021_2026.csv`.
2. Isolated the post-2024 counterparty recovery regime (2024-2026 opened cases) per `WTI_2027_Capital_Allocation_Standard.pdf` Section 1.2(c), distinguishing cash settlement (`RECOVERED`), competing insolvency abandonment (`ABANDONED_INSOLVENT`), statutory expiry at 36 months (`TIME_BARRED_CLOSED`, Polish Civil Code art. 819), and right-censored `OPEN` files at `2026-12-31`.
3. Fitted right-censored cause-specific Weibull competing-risks cumulative incidence to 36 months per book and applied the pooled 2024-2026 conditional settled-to-claimed payout ratio ({s3p['pooled_payout_ratio']:.4f}), yielding `LODZ-TRAN` 36-month CIF {books['LODZ-TRAN']['s3_cif_36m_pct']:.2f}%, `POMO-PORT` {books['POMO-PORT']['s3_cif_36m_pct']:.2f}%, and `MALO-COLD` {books['MALO-COLD']['s3_cif_36m_pct']:.2f}%; rejected single-event Kaplan-Meier censoring insolvent exits (`LODZ-TRAN` inflated to {books['LODZ-TRAN']['s3_km_pln']:,.2f} PLN/EVY), 2024-2026 closed-cases-only ratios (`LODZ-TRAN` understated at {books['LODZ-TRAN']['s3_closed_only_pln']:,.2f}, slow-arbitration `MALO-COLD` inflated to {books['MALO-COLD']['s3_closed_only_pln']:,.2f} by ignoring pending 36-month time-bar exits), and full-ledger 2021-2026 closed ratios (`LODZ-TRAN` {books['LODZ-TRAN']['s3_direct_pln']:,.2f}).
4. Validated out-of-time by censoring 2024-2025 cases at `2025-12-31` and predicting 2026 conditional recovery probabilities among open files (MAE {fal['f3_mae_rec_prob']['golden']:.4f} vs {fal['f3_mae_rec_prob']['rigorous']:.4f} single-event KM, {fal['f3_mae_rec_prob']['ofs']:.4f} closed-only, {fal['f3_mae_rec_prob']['direct']:.4f} full-ledger closed, and {fal['f3_mae_rec_prob']['cutoff']:.4f} mature 2021-2023; exact and binned Aalen-Johansen, book-specific payout ratio, pooled-shape Weibull, PWE-6/12, borrowed 2021-2026 Cause-1 timing, face-weighted AJ, 2025-2026 Cause-2, cause-specific Gamma, cause-specific Log-Normal, and 30-day month basis all sit inside every band).
5. Result: Projected 2027 ultimate subrogation recovery offset per EVY is `MALO-COLD` {books['MALO-COLD']['s3_subrog_pln']:,.2f} (band {books['MALO-COLD']['s3_band'][0]:,.2f} to {books['MALO-COLD']['s3_band'][1]:,.2f}), `POMO-PORT` {books['POMO-PORT']['s3_subrog_pln']:,.2f} ({books['POMO-PORT']['s3_band'][0]:,.2f} to {books['POMO-PORT']['s3_band'][1]:,.2f}), `MAZO-DIST` {books['MAZO-DIST']['s3_subrog_pln']:,.2f} ({books['MAZO-DIST']['s3_band'][0]:,.2f} to {books['MAZO-DIST']['s3_band'][1]:,.2f}), `WIEL-AGRI` {books['WIEL-AGRI']['s3_subrog_pln']:,.2f} ({books['WIEL-AGRI']['s3_band'][0]:,.2f} to {books['WIEL-AGRI']['s3_band'][1]:,.2f}), `SLAS-HAUL` {books['SLAS-HAUL']['s3_subrog_pln']:,.2f} ({books['SLAS-HAUL']['s3_band'][0]:,.2f} to {books['SLAS-HAUL']['s3_band'][1]:,.2f}), `DOLN-CONS` {books['DOLN-CONS']['s3_subrog_pln']:,.2f} ({books['DOLN-CONS']['s3_band'][0]:,.2f} to {books['DOLN-CONS']['s3_band'][1]:,.2f}), and `LODZ-TRAN` {books['LODZ-TRAN']['s3_subrog_pln']:,.2f} ({books['LODZ-TRAN']['s3_band'][0]:,.2f} to {books['LODZ-TRAN']['s3_band'][1]:,.2f}) PLN/EVY.

### Combine

1. Evaluated `NetMargin_2027(b) = EVY_2027(b) * (Rate_2027(b) * (1 - Comm(b)) - UltLossCost_2027(b) + SubrogOffset_2027(b)) / 1,000,000 - FixedOH_2027(b)` and `RoAC_2027(b) = 100 * NetMargin_2027(b) / RequiredCapital_2027(b)` across all seven approved books in `tariff_and_capital_plan_2027.xlsx` (`APPROVED_2027` only; corporate facilities distractors `warsaw_hq_utility_meters_2026.csv`, `company_pool_car_mileage_2026.xlsx`, and `WTI_Office_Sustainability_Note_2026.pdf` excluded per Standard Section 1.1).
2. Ranked books strictly descending by projected 2027 RoAC and admitted sequentially while `RoAC >= {fig['hurdle_roac_pct']:.1f}%` and cumulative economic capital `<= PLN {fig['cap_pln_m']:.1f}M`: Admit 3 books in priority order (`#1 SLAS-HAUL` {books['SLAS-HAUL']['roac_2027_pct']:+.2f}% RoAC, PLN {books['SLAS-HAUL']['net_margin_2027_pln_m']:+.2f}M margin, PLN {books['SLAS-HAUL']['required_capital_2027_pln_m']:.1f}M capital; `#2 POMO-PORT` {books['POMO-PORT']['roac_2027_pct']:+.2f}%, PLN {books['POMO-PORT']['net_margin_2027_pln_m']:+.2f}M, PLN {books['POMO-PORT']['required_capital_2027_pln_m']:.1f}M; `#3 WIEL-AGRI` {books['WIEL-AGRI']['roac_2027_pct']:+.2f}%, PLN {books['WIEL-AGRI']['net_margin_2027_pln_m']:+.2f}M, PLN {books['WIEL-AGRI']['required_capital_2027_pln_m']:.1f}M), deploying PLN {fig['capital_deployed_pln_m']:.1f}M with PLN {fig['capital_headroom_pln_m']:.1f}M unallocated headroom (admitted total margin PLN {fig['admitted_total_margin_pln_m']:.2f}M, blended RoAC {fig['admitted_blended_roac_pct']:.2f}%). Defer 4 books: `#4 MALO-COLD` ({books['MALO-COLD']['roac_2027_pct']:+.2f}%, clears hurdle but would push cumulative capital to PLN 77.2M > 60.0M), `#5 LODZ-TRAN` ({books['LODZ-TRAN']['roac_2027_pct']:+.2f}%), `#6 DOLN-CONS` ({books['DOLN-CONS']['roac_2027_pct']:+.2f}%), and `#7 MAZO-DIST` ({books['MAZO-DIST']['roac_2027_pct']:+.2f}%).
3. Independence and stability checks: dropping Step 1 alone (Paid CL or Incurred CL) drops `SLAS-HAUL` and admits `MAZO-DIST`; dropping Step 2 alone drops `WIEL-AGRI` and admits `DOLN-CONS`; dropping Step 3 alone admits `LODZ-TRAN` and drops `WIEL-AGRI`. Across all {fig['n_variants']} named blind variants, all {fig['cartesian']['total']:,} Cartesian combinations, and all {fig['perturbations_5pct']['n_tests']} +/-5% component perturbations, zero slate flips occur (minimum `#3` vs `#4` gap +{fig['cartesian']['min_rank3_rank4_gap_pp']:.2f} pp across every Cartesian combination).
4. Composite 2025-2026 out-of-time falsification (arithmetic mean of the three per-step out-of-time MAE ratios relative to golden) confirms the golden specification (`{fal['composite_ratio']['golden']:.2f}x`) decisively beats standard textbook shortcuts (`rigorous`, Paid CL + extensive-only logit + single-event KM, `{fal['composite_ratio']['rigorous']:.2f}x`), single-adjustment shortcuts (`ofs`, linear closed-claim completion + flat book-average endorsement ratio + closed-cases-only subrogation, `{fal['composite_ratio']['ofs']:.2f}x`), and direct raw ledger averages (`direct`, zero-development raw incurred + flat carry-forward EVY + full-ledger 2021-2026 closed subrogation, `{fal['composite_ratio']['direct']:.2f}x`).

## Alternative Answers / Paths

### Valid alternative routes

1. Berquist-Sherman adequacy-adjusted Incurred development (`V_S1_adequacy_adj_incurred`): computes each book's mean 2024-2025 open-case-reserve adequacy ratio `adeq(b) = mean[case_res / (cum_paid / c^gamma - cum_paid)]`, rescales 2024-2026 open case reserves by `1 / max(adeq(b), 0.35)`, and sums `cum_paid + adjusted_case_res` over 2024-2026 EVY, keeping the exact 3-book priority slate (`SLAS-HAUL` {v_adj['roac']['SLAS-HAUL']:+.2f}%, `POMO-PORT` {v_adj['roac']['POMO-PORT']:+.2f}%, `WIEL-AGRI` {v_adj['roac']['WIEL-AGRI']:+.2f}% vs `MALO-COLD` {v_adj['roac']['MALO-COLD']:+.2f}%).
2. Non-parametric piecewise-linear mature operational-time interpolation (`V_S1_piecewise_interp`): replaces parametric `c^gamma` with bin-interpolated mature AY 2019-2023 closure-to-paid curves, preserving the exact admitted slate (`SLAS-HAUL` {v_int['roac']['SLAS-HAUL']:+.2f}%, `POMO-PORT` {v_int['roac']['POMO-PORT']:+.2f}%, `WIEL-AGRI` {v_int['roac']['WIEL-AGRI']:+.2f}%).
3. Direct 1-step total earned-ratio quadratic WLS (`V_S2_1step_wls`) or non-parametric 2D tier-by-rate lookup (`V_S2_bin2d_nonparam`): models extensive renewal and mid-term endorsements in one direct step per fleet tier rather than two stages, keeping the exact admitted slate (`WIEL-AGRI` {v_1st['roac']['WIEL-AGRI']:+.2f}% / {v_b2d['roac']['WIEL-AGRI']:+.2f}%, `DOLN-CONS` {v_1st['roac']['DOLN-CONS']:+.2f}% / {v_b2d['roac']['DOLN-CONS']:+.2f}%).
4. Exact event-time non-parametric Aalen-Johansen CIF (`V_S3_aj_exact`): estimates 36-month subrogation cumulative incidence without parametric Weibull assumptions, keeping the exact admitted slate (`POMO-PORT` {v_aje['roac']['POMO-PORT']:+.2f}%, `MALO-COLD` {v_aje['roac']['MALO-COLD']:+.2f}%, `LODZ-TRAN` {v_aje['roac']['LODZ-TRAN']:+.2f}%).
5. Cause-specific Gamma survival competing-risks CIF (`V_S3_gamma_cs`): replaces Cause-1 Weibull with Gamma survival while retaining competing insolvency exits, keeping the exact admitted slate (`POMO-PORT` {v_gam['roac']['POMO-PORT']:+.2f}%, `MALO-COLD` {v_gam['roac']['MALO-COLD']:+.2f}%, `LODZ-TRAN` {v_gam['roac']['LODZ-TRAN']:+.2f}%).
6. Joint cross-specification (`V_J1_adjInc_1step_ajExact`): combines adequacy-adjusted Incurred development, 1-step WLS fleet exposure, and exact Aalen-Johansen subrogation CIF simultaneously, preserving the exact 3-book priority slate (`SLAS-HAUL` {v_j1['roac']['SLAS-HAUL']:+.2f}%, `POMO-PORT` {v_j1['roac']['POMO-PORT']:+.2f}%, `WIEL-AGRI` {v_j1['roac']['WIEL-AGRI']:+.2f}% vs `MALO-COLD` {v_j1['roac']['MALO-COLD']:+.2f}%).

### Tempting wrong approaches

1. Textbook Paid Chain-Ladder + extensive-only logistic retention + single-event Kaplan-Meier (`rigorous`): falsely admits `MAZO-DIST` ({r_rig['roac']['MAZO-DIST']:+.2f}%), `POMO-PORT` ({r_rig['roac']['POMO-PORT']:+.2f}%), and `LODZ-TRAN` ({r_rig['roac']['LODZ-TRAN']:+.2f}%) while dropping `SLAS-HAUL` ({r_rig['roac']['SLAS-HAUL']:+.2f}%) and `WIEL-AGRI` ({r_rig['roac']['WIEL-AGRI']:+.2f}%); ruled out by 2025-2026 falsification (`composite {fal['composite_ratio']['rigorous']:.2f}x`).
2. Incurred Chain-Ladder (`inc_cl_only`) or direct raw ledger averages (`direct`): failing to correct opposing 2024-2026 case-reserve strengthening in Katowice and weakening in Warsaw places `MAZO-DIST` first (`{r_inc['roac']['MAZO-DIST']:+.2f}%` under Incurred CL, `{r_dir['roac']['MAZO-DIST']:+.2f}%` under raw averages) and drops `SLAS-HAUL` outside the top 3 (`{r_inc['roac']['SLAS-HAUL']:+.2f}%` / `{r_dir['roac']['SLAS-HAUL']:+.2f}%`), while flat 2026 EVY and full-ledger closed-case subrogation also drop `WIEL-AGRI` (`{r_dir['roac']['WIEL-AGRI']:+.2f}%`) and admit `LODZ-TRAN` (`{r_dir['roac']['LODZ-TRAN']:+.2f}%`); ruled out by F1 incremental paid development, reserve-adequacy divergence, and 2025-2026 falsification (`composite {fal['composite_ratio']['direct']:.2f}x`).
"""
    assert "\u2014" not in text and "\u2013" not in text, "Em/en dash detected in submission.md!"
    with open(SUB_PATH, "w", encoding="utf-8") as f:
        f.write(text.lstrip())
    print(f"Wrote {SUB_PATH} ({len(text):,} chars).")


if __name__ == "__main__":
    write_submission()
