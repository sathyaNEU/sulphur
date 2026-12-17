# leak check, ag_task14

**Verdict: REVIEW.** 14 files read, 30 golden figures and 2 candidate names taken from submission.md, 25 stump terms taken from the design note.

LEAK stops the ship. REVIEW is a reader's call and the /leak-check command's solver's-eye pass reads every REVIEW line. INFO is a sweep that ran and found nothing or was skipped.

Stump terms swept: commercial, substation, outage, sqlite, active, missed, weather, exceedance, firmware, capacity, growth, tariff, cutover, golden, calendar-, hourly, cantonal, poisson, overload, pinned, feeder, conformed, contract, mn-rel-, counts

## 1 file names (REVIEW 1)
- **REVIEW** `mittelland_grid_conformation_etl.py`: code shipped in the input pack, confirm it is in-fiction and carries no construction of the answer

## 4 design-note vocabulary (REVIEW 1)
- **REVIEW** `standard_mn_rel_2028.pdf`: 21 of 25 stump-paragraph terms appear (commercial, substation, outage, sqlite, active, weather); read whether the document names the move

## 10 container metadata (INFO 1)
- **INFO** `-`: container gate PASS (PASS: 0 FAIL, 0 WARN)

## 12 client quality check (INFO 2)
- **INFO** `-`: 14 usable files (10 or more required)
- **INFO** `-`: 5 file categories: code, database, document, spreadsheet, structured (2 or more required)

## 2 author vocabulary (clean)

## 3 answer figures in the pack (clean)

## 5 announcements (clean)

## 6 ranking artifacts (clean)

## 7 hidden content (clean)

## 8 column names (clean)

## 9 dates after the setting (clean)

## 11 prompt gate (clean)

## Solver's-eye read (Pass 2, isolated `leak-reader` + post-scrub confirmation)

- **Overall verdict:** `CLEAN` (0 answer leaks, 0 candidate rankings, 0 method announcements, 0 single-fact shortcuts, 0 post-as-of dates).
- **REVIEW #1 (`mittelland_grid_conformation_etl.py`) — ruled `harmless`:** In-fiction legacy v1.8.0 Aarau conformation pipeline carrying zero FY2028/29 penalty computation, zero posture classification (`PostureBandClassifier` removed from v1.8.0), and explicitly reporting `FY2028/29 Reliability Penalty Bridge: NOT_IMPLEMENTED_IN_V1_8`. The minor Pass 2 terminology leftovers flagged by the isolated `leak-reader` (`conformed_tensor_cells`, `above_notch`, `snow_idx`, redundant header comment, and synthetic `+ 1` in the latch-off heartbeat branch) were scrubbed (`conformed_busbar_cells`, `above_tier_threshold`, `precip_idx`, authentic duplicate heartbeat rollup `prev_cnt + raw_cnt`) and verified zero occurrences on rebuild with identical conformation seal `SEAL-MITTELLAND-2027-80F464C4DE6D`.
- **REVIEW #2 (`standard_mn_rel_2028.pdf`) — ruled `harmless`:** Defines scope (Cantons AG/SO/LU, excluding the 3 out-of-territory Swiss energy archives), schema conformation rules, the three FY2028/29 penalty estimands, posture bands, ranking rule, and deliverables cleanly without naming or hinting at any estimation algorithm, parametric family, or candidate ranking.
