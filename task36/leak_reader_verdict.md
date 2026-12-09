## Solver's-eye read (task36)

Verdict: REVIEW lines all harmless. Overall CLEAN.

### Questions 1 to 6
1. Method announced: none that fixes an analytical method. Business definitions only: prompt "Take each estate's homes that have not fallen empty since 1 April 2021" (population, filed WHAT); PDF 5.4 "a home's band is the one the programme's full SAP assessment would give it. Band C is a SAP rating of 69 to 80." and 3.2 "The asset team keeps a table of the typical SAP improvement each measure gives" (names a table, not a procedure). PDF 6.1 "price fabric measures first" is procurement, not analysis.
2. Candidates ranked: none. The TSM workbook scores satisfaction by estate (unrelated to band C); estates.csv and the PDF table give homes, build era, heating only.
3. Helper-only artifact: none. improvement_table.xlsx ("Asset Management. Reviewed October 2024") and its band scale are the organisation's planning tables (named in PDF 3.2).
4. Answer leak: none. No share, count or estate list below band C anywhere. Weakest context: PDF 5.5 "14.6 million pounds" and 4,720 homes, neither is a graded figure.
5. Filed sentence read literally: PDF 5.3 "An estate goes in ... if one home in five or more would still be below band C on 1 January 2030 with nothing done but the void standard's works." Literal result: threshold is 20 per cent, inclusive, on the estate's homes at 1 Jan 2030. PDF 4.2 "A succession or a mutual exchange passes the home straight to the next tenant: the home does not fall empty" fixes what counts as a void (matches tenancy_register how_began). PDF 4.1 "brought up to at least band C before it is let again". All are definitions of WHAT, not HOW.
6. One thing: none found that makes it routine. The nearest is PDF 5.4 plus prompt "the programme's full SAP assessment", and epc_certificates.csv carrying only RdSAP (assessment_type has a single value, RdSAP 9730), which signals that lodged bands are not the SAP band. That settles only that a correction is needed, not its form; a fitted estimate is still required. Remaining asks (void-fall-empty share, average SAP uplift since assessment, 2030 share) are analysis or estimation, plus reading procedure (tenancy end reasons coded in mixed forms, e.g. Died/DECD, are texture; superseded certificates are hygiene).

### Realism and dates
None blocking. PDF creation stamp 8 Nov 2024 precedes the 21 Nov 2024 committee date (plausible draft). Mixed end_reason codes (TERM/Moved out, DECD/Died) and estate name variants (TANYARD ESTATE, RAVEL CT) read as genuine system mess. Works 2022-24 programme vs paper's "2022 funding round" consistent. TSM workbook is a clean unlabelled distractor.

### REVIEW verdicts
1. asset_strategy_2025.pdf term overlap (calder, certificates, linnet, certificate, tenancy, hobart): harmless. It names estates, certificates and tenancies as nouns in the committee's own text (section 2 table, 4.1, 4.2, 5.3); it states no way to estimate a share below a band, treat certificates (nothing on superseded or RdSAP versus SAP), or project tenancies.
2. Estates beside numbers (PDF, properties.csv, TSM xlsx): harmless. PDF gives home counts, build era, heating; properties.csv gives per-home type, built band, heating; TSM gives satisfaction percentages. None ranks or scores estates on share below band C at 1 January 2030.
3. PDF column words (Estate, built, completed, contractor, heating): harmless. It reads as the organisation's own committee paper (paper number AD/24/31, author, chair, risks, timetable, recommendations), and the column words appear as ordinary prose ("Built", "Heating" table headings, "completed jobs", "Contractors will be asked"), not as a data dictionary or field guide.
4. prompt.txt: harmless. "Which of our estates should go into..." is a natural plain question; "programme" is UK spelling matching the UK housing client (Cressfield Homes, GBP, SAP) and the PDF's own "programme". Neither reads as templated.
