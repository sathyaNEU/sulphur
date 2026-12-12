# leak check, task38

**Verdict: REVIEW.** 17 files read, 62 golden figures and 2 candidate names taken from submission.md, 25 stump terms taken from the design note.

LEAK stops the ship. REVIEW is a reader's call and the /leak-check command's solver's-eye pass reads every REVIEW line. INFO is a sweep that ran and found nothing or was skipped.

Stump terms swept: ode-fyn, aar-ost, ros-sjl, esb-vst, kol-syd, cph-mtr, missed, clawback, examination, misses, reflex, standard, result, counts, post-sunset, bilateral, operational, hurried, reviews, texture, definition, freeze, checks, marginal, calendar

## 1 file names (REVIEW 1)
- **REVIEW** `clearing_etl_ingest_pipeline.py`: code shipped in the input pack, confirm it is in-fiction and carries no construction of the answer

## 4 design-note vocabulary (REVIEW 1)
- **REVIEW** `KPR_AML_2027_audit_standard.pdf`: 18 of 25 stump-paragraph terms appear (ode-fyn, aar-ost, ros-sjl, esb-vst, kol-syd, cph-mtr); read whether the document names the move

## 9 dates after the setting (REVIEW 1)
- **REVIEW** `clearing_hub_crosswalk_and_2027_plan.xlsx`: 32 ISO dates after 2027-01-09, e.g. 2027-01-19, 2027-01-20, 2027-02-01, 2027-02-15, 2027-03-01

## 10 container metadata (INFO 1)
- **INFO** `-`: container gate PASS (PASS: 0 FAIL, 0 WARN)

## 12 client quality check (INFO 2)
- **INFO** `-`: 17 usable files (10 or more required)
- **INFO** `-`: 3 file categories: code, document, spreadsheet (2 or more required)

## 2 author vocabulary (clean)

## 3 answer figures in the pack (clean)

## 5 announcements (clean)

## 6 ranking artifacts (clean)

## 7 hidden content (clean)

## 8 column names (clean)

## 11 prompt gate (clean)


## Solver's-eye read

Isolated `leak-reader` Pass 2 read on fresh scratch copy of `prompt.txt` (`190229a66ed6733d1bdefe60e92b65c5`) and `target.zip` (`0075ead04e3ff1bcc790c20328c15f27`), 2026-12-10; `prompt.txt` was subsequently tightened to `f53da8e89bba0ac324ae17e214032af8` (removing the Section 4.1 wording repeat, channel taxonomy enumeration, and internal file-layout specs, with zero new hints or pack mentions) while `target.zip` remained byte-identical (`0075ead04e3ff1bcc790c20328c15f27`):

### Questions 1 to 6

1. **A method or step announced.** No statistical or analytical estimation procedure is announced anywhere in `prompt.txt`, `KPR_AML_2027_audit_standard.pdf`, `clearing_hub_crosswalk_and_2027_plan.xlsx`, `clearing_etl_ingest_pipeline.py`, or the CSVs; `prompt.txt` and `KPR_AML_2027_audit_standard.pdf` (Section 4.1) leave methodology open (`"Audit triage submissions employ estimates as accurate as the historical clearing record supports across all three channels, grounded in verifiable checks against the closed 2023 to 2026 archives."`). Scope, window, population, deduplication, and plan-precedence governance rules are stated verbatim in `KPR_AML_2027_audit_standard.pdf`:
   - Section 1.2 (cut-off/window): `"The 2027 cutover audit assessment rests on closed clearing books as of 31 December 2026, covering historical records through 31 December 2026 inclusive across the full commercial clearing archive."`
   - Section 1.3 (perimeter/exclusions): `"The examination perimeter covers Kattegat PayRail's seven commercial instant-rail regional clearing hubs (AAL-NRD, AAR-OST, CPH-MTR, ESB-VST, KOL-SYD, ODE-FYN, and ROS-SJL). Internal treasury nostro accounts (INTERNAL_TREASURY_NOSTRO), legacy custody sandboxes (LEGACY_CUSTODY_SANDBOX), retail card issuance fee ledgers, and branch ATM cash logistics sit outside the instant-rail audit perimeter."`
   - Section 1.4 (legacy code mapping): `"Clearing records generated prior to the 1 January 2025 platform unification carry legacy regional identifiers (DK-NJL-01 through DK-SJL-07) corresponding one-to-one with canonical hub codes in the hub code crosswalk."`
   - Section 1.5 (deduplication): `"Each unique structuring alert episode (episode_ref), push-payment dispute case (case_id), and perpetual-KYC wallet review (review_id) enters the audit record once; automated retransmission duplicates carry the same primary key."`
   - Section 2.2 (plan supersession): `"Binding 2027 cleared DKK volumes, planned push-payment dispute counts, active monitored wallet counts, and 2027 statutory close-freeze dates effective at the 1 January 2027 cutover are those marked APPROVED_2027 in the 2027 planning workbook; earlier DRAFT_2026 rows are superseded."`
   - Section 3.1 (Channel 1 scope): `"Channel 1 measures projected 2027 gross DKK value of all cross-border structuring episodes (confirmed illicit split-transfer chains, excluding cleared benign commercial alerts) occurring across calendar year 2027 under the approved 2027 operating schedule, divided by approved 2027 cleared DKK volume and scaled by 10,000. Confirmed structuring activity is observed across two post-clearing channels: Kattegat's automated transaction-monitoring alerts (CONFIRMED_AML_STRUCTURING) and external counterparty or Hvidvasksekretariatet Section 26 inquiries."`
   - Section 3.2 (Channel 2 scope/cohort window): `"Channel 2 measures projected 2027 gross DKK confirmed push-payment fraud loss across approved 2027 planned dispute volumes (case-level fraud probability multiplied by hub mean confirmed fraud ticket DKK), divided by approved 2027 cleared DKK volume and scaled by 10,000, evaluated within the standard 120-business-day adjudication horizon."` and `"The closed 2023 to 2026 dispute archive covers matured cohorts opened through 8 July 2026 that completed their 120-business-day horizon by 31 December 2026."`
   - Section 3.3 (Channel 3 scope/panel): `"defined as planned active wallets multiplied by each hub's continuous active time share in the ILLICIT_MULE state and mean verified annualized illicit flow per active mule wallet-year, divided by approved 2027 cleared DKK volume and scaled by 10,000. The historical 2024 to 2026 continuous surveillance panel comprises all accounts carrying status ACTIVE_2024_2026 in the monitored wallet roster; accounts with status CLOSED_PRE_2024 had no active monitoring exposure during 2024 to 2026."`
2. **Candidates already ranked.** `none`
3. **A helper-only artifact.** `none` (every file has an in-fiction operational or governance purpose; no analyst README, data dictionary, QA memo, or helper script is shipped).
4. **An answer leak.** `none`
5. **A filed sentence read literally.** `KPR_AML_2027_audit_standard.pdf` Sections 1.3 to 1.5, 2.1, 2.2, and 3.1 to 3.3 literally pin the 7-hub commercial perimeter, pre-2025 crosswalk, primary-key deduplication, `APPROVED_2027` plan supersession, disjoint sum `Ch1 + Ch2 + Ch3` in bps over `APPROVED_2027` cleared DKK volume, unrounded descending ranking with gross-DKK tie-break, 3-hub examination cap (or none if all zero), all confirmed structuring episodes under the approved 2027 schedule (Ch1), post-sunset 120-business-day APP/BEC fraud loss over matured cohorts opened through `2026-07-08` (Ch2), and continuous active `ILLICIT_MULE` time share across `ACTIVE_2024_2026` wallets (Ch3).
6. **One thing.** `none`. No single file, sentence, column, or pattern makes most of what the prompt asks routine. Each of the three channels turns on distinct empirical analysis over separate large archives (Ch1 dual-channel structuring across `tm_structuring_alerts_2024_2026.csv`, `fiu_correspondent_inquiries_2024_2026.csv`, and `clearing_ops_calendar_2024_2026.csv`; Ch2 counterfactual post-sunset 120-business-day fraud risk in `app_dispute_cases_2023_2026.csv`; Ch3 longitudinal continuous-time state occupancy in `pkyc_wallet_reviews_2024_2026.csv` and `pkyc_monitored_wallet_roster_2024_2026.csv`). Only perimeter filtering, legacy hub-code harmonization, deduplication, and `APPROVED_2027` selection turn on reading stated definitions.

### Realism and dates

- Timestamps and cutoff consistency are clean overall: all historical CSV archive rows close on or before `2026-12-31`, all ZIP entry timestamps precede the `2027-01-09` as-of date and match internal document dates and S3 `upload_utc` entries, and `clearing_hub_crosswalk_and_2027_plan.xlsx` carries clean Excel metadata with no hidden sheets.
- Minor non-blocking realism notes: `clearing_gateway_sla_log_2023_2026.csv` carries whole-market quarterly instant-clearing volume (`588.87` to `762.23` DKK bn) versus Kattegat's 7-hub annual commercial volume (`348` DKK bn); the four `2026-12-18` raw drop CSVs focus on the single dwell-buffer event date; and `clearing_ops_calendar_2024_2026.csv` allocates lower IDs to freeze blocks than maintenance entries. None of these leak any answer, method, or candidate rank.

### REVIEW verdicts

1. **Sweep 1 (`clearing_etl_ingest_pipeline.py`) - `harmless`.** Genuine in-fiction production S3 batch staging ingestor (`kpr-clearing-etl-ingestor` v4.18.2, deployed `2026-11-24`). Handles only S3 drop discovery, `getETLLastDate()` watermark and 5-minute dwell-buffer filtering, rail-scope filtering, schema validation, header-payload inner joins, and SQLite staging persistence; carries no construction of any audit figure, projection, or hub ranking.
2. **Sweep 4 (`KPR_AML_2027_audit_standard.pdf`, main-thread ruling per H35) - `harmless`.** Matched terms are the 6 regional clearing hub names (`ode-fyn`, `aar-ost`, `ros-sjl`, `esb-vst`, `kol-syd`, `cph-mtr`) plus generic governance words (`examination`, `standard`, `post-sunset`, `bilateral`, `clawback`, `operational`, `reviews`, `freeze`, `counts`, `checks`, `calendar`). The PDF states only declarative WHAT scope, population, and cutover definitions and never names or hints at capture-recapture, competing risks, Weibull, Nelson-Aalen, MMPP, or length-biased sampling.
3. **Sweep 9 (`clearing_hub_crosswalk_and_2027_plan.xlsx`: 32 ISO dates after `2027-01-09`) - `harmless`.** All 32 post-`2027-01-09` ISO dates are forward-looking scheduled `start_date`/`end_date` entries on `ops_schedule_2027` for calendar year 2027 (`2027-01-19` to `2027-12-15`), authored in Nov-Dec 2026; no historical record or file timestamp postdates `2027-01-09`.

**Final leak-check verdict:** `PASS` (0 leaks; all 3 REVIEW lines ruled `harmless`).
