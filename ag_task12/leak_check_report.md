# leak check, ag_task12

**Verdict: REVIEW.** 14 files read, 68 golden figures and 28 candidate names taken from submission.md, 25 stump terms taken from the design note.

LEAK stops the ship. REVIEW is a reader's call and the /leak-check command's solver's-eye pass reads every REVIEW line. INFO is a sweep that ran and found nothing or was skipped.

Stump terms swept: tamp-pirk, bundle, joen-karj, kuop-savo, nonlinear, deconvolution, missed, etuoik, auction, employer, statutory, valuation, conservation, reflex, bundles, batches, settlement, active, pooled, standard, linear, bearer, monthly, ledger, historical

## 3 answer figures in the pack (REVIEW 10)
- **REVIEW** `SKO_Recovery_Valuation_Standard_2027.pdf`: golden figure 52.0 appears: ...y Rate Portfolio Execution Mandate Internal Legal 52.0% or higher Retain pool for in-house legal foreclo...
- **REVIEW** `SKO_Recovery_Valuation_Standard_2027.pdf`: golden figure 32.0 appears: ...e legal foreclosure and enforcement Hybrid Agency 32.0% to under 52.0% Co-service with external Finnish...
- **REVIEW** `closed_bundle_loan_schedule_2022_2026.csv`: golden figure 108.67 appears: ...,CLD-004677,VAAS-POHJ,PAR-CLD-004677,TIMBERLAND,2,108.67 MAN-004678,BND-00787,CLD-004678,VAAS-POHJ,PAR-CLD...
- **REVIEW** `closed_bundle_loan_schedule_2022_2026.csv`: golden figure 107.09 appears: ...D-024162,SK-P3,PAR-CLD-024162,COMMERCIAL_RETAIL,2,107.09 MAN-024163,BND-04044,CLD-024163,SK-P3,PAR-CLD-024...
- **REVIEW** `delinquent_account_ledger_2022_2026.csv`: golden figure 108.67 appears: ...RY_SNAPSHOT,2696.40,1822484-6,PUBLIC_SERVICES,116,108.67 LDG-004105,ACC-JYV-0041,BOR-JYV-0041,JYVA-KESK,PA...
- **REVIEW** `delinquent_account_ledger_2022_2026.csv`: golden figure 107.09 appears: ...ORY_SNAPSHOT,3806.81,1826374-9,TIMBER_FORESTRY,67,107.09 LDG-008829,ACC-KOU-0153,BOR-KOU-0153,KOUV-KYMI,PA...
- **REVIEW** `kiinteistorekisteri_mortgage_deeds_2021_2026.csv`: golden figure 108.67 appears: ...66.55 DEED-002758,PAR-ACT-POR-0102,1,SAVO_KARJALA,108.67,10-06-2022,155.15 DEED-002759,PAR-ACT-POR-0103,1,...
- **REVIEW** `kiinteistorekisteri_mortgage_deeds_2021_2026.csv`: golden figure 107.09 appears: ...05.05 DEED-004242,PAR-ACT-VAA-0310,1,SAVO_KARJALA,107.09,2024-02-21,143.73 DEED-004243,PAR-ACT-VAA-0311,1,...
- **REVIEW** `kiinteistorekisteri_mortgage_deeds_2021_2026.csv`: golden figure 107.24 appears: ...8,PAR-CLD-003776,1,SAVO_KARJALA,101.48,22-11-2021,107.24 DEED-009759,PAR-CLD-003777,1,EXTERNAL_CREDITOR,19...
- **REVIEW** `ulosotto_creditor_docket_2024_2026.csv`: golden figure 107.09 appears: ...RING,3475.25,2024-Q1,2024-02-15,GARNISHMENT_PANEL,107.09,22.53,0.00 DKT-004704,WRK-02104,1830211-1,KUOP-SA...

## 4 design-note vocabulary (REVIEW 2)
- **REVIEW** `Core_Banking_Migration_Note_2024.pdf`: 13 of 25 stump-paragraph terms appear (tamp-pirk, bundle, joen-karj, kuop-savo, auction, employer); read whether the document names the move
- **REVIEW** `SKO_Recovery_Valuation_Standard_2027.pdf`: 9 of 25 stump-paragraph terms appear (auction, statutory, valuation, settlement, active, standard); read whether the document names the move

## 6 ranking artifacts (REVIEW 2, INFO 1)
- **REVIEW** `SKO_Recovery_Valuation_Standard_2027.pdf`: names 8 of 28 answer-set candidates beside numbers; confirm it does not rank them on the decision question
- **REVIEW** `regional_credit_pool_master.xlsx`: names 7 of 28 answer-set candidates beside numbers; confirm it does not rank them on the decision question
- **INFO** `Core_Banking_Migration_Note_2024.pdf`: names 8 of 28 answer-set candidates; confirm it does not rank them on the decision question

## 9 dates after the setting (REVIEW 1)
- **REVIEW** `headquarters_it_licenses_2026.json`: 4 ISO dates after 2026-10-31, e.g. 2027-01-31, 2027-03-31, 2027-04-30, 2027-06-30

## 10 container metadata (INFO 1)
- **INFO** `-`: container gate PASS (PASS: 0 FAIL, 0 WARN)

## 12 client quality check (INFO 2)
- **INFO** `-`: 14 usable files (10 or more required)
- **INFO** `-`: 3 file categories: document, spreadsheet, structured (2 or more required)

## 1 file names (clean)

## 2 author vocabulary (clean)

## 5 announcements (clean)

## 7 hidden content (clean)

## 8 column names (clean)

## 11 prompt gate (clean)


## Solver's-eye read (v2 isolated leak-reader)

- **Verdict:** `CLEAR`
- **Summary:** Zero answer leaks, zero Gate G ranking artifacts, zero helper-only files, zero modeling-method announcements, and zero post-cutoff realized dates. All 9 mechanical `REVIEW` lines confirmed `harmless`.
