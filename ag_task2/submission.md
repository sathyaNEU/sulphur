## Tags

Survey Research & Official Statistics; Census, register & administrative-data quality.
Task type: settlement statement of a register count for an intergovernmental transfer. Analysis type: Data Extraction & Conformation (ETL / Pipeline Build).

## Final Recommendation

The 2027 budget should hold reserve class 36 for Zahodna Slovenija and reserve class 39 for Vzhodna Slovenija, not the lower classes 33 and 37 that follow when each late posting is read on its own and the cadastre as read for the provisional count is taken as the housing stock.

Verification takes 2,078 dwellings off the provisional count in Zahodna Slovenija and 1,777 in Vzhodna Slovenija. Postings made after the provisional reading make 2,082 and 1,725 dwellings newly occupied and leave 1,002 and 1,094 vacated. The stock adds 1,278 and 1,134 occupied dwellings the dwelling register lacked and removes 657 and 353 occupied dwellings it still held after they had left the stock.

## Supplementary Questions

### settlement_statement_occupied_dwellings_2026.docx

The signed settlement statement: the reconciliation from the provisional count to the settled count for each cohesion region, the amount due and the reserve class on page 1.

1. Dwellings that come off because nobody registered there was living in them on 1 January 2026, and dwellings the inspectors found empty that were left only after that date:
   a. Zahodna Slovenija: 2,078 come off (1,990 to 2,140); 1,552 left on or after the reference date (1,505 to 1,696).
   b. Vzhodna Slovenija: 1,777 come off (1,723 to 1,830); 1,201 left on or after the reference date (1,165 to 1,295).
2. Dwellings that became occupied, and dwellings that stopped being occupied, through postings made after the provisional count:
   a. Zahodna Slovenija: 2,082 newly occupied (2,020 to 2,144); 1,002 vacated (946 to 1,032).
   b. Vzhodna Slovenija: 1,725 newly occupied (1,673 to 1,777); 1,094 vacated (1,061 to 1,127).
3. Occupied dwellings in the housing stock on 1 January 2026 that the dwelling register lacked as the provisional count read it, and occupied dwellings it still held that had left the stock:
   a. Zahodna Slovenija: 1,278 lacked (1,240 to 1,316); 657 left the stock (637 to 677).
   b. Vzhodna Slovenija: 1,134 lacked (1,100 to 1,168); 353 left the stock (342 to 364).

### settlement_items_dwellings_added_removed.csv

One row per dwelling added or removed, with its cohesion region, municipality, the item it is booked under, the change (plus or minus one), its address and dwelling number, and its building part where the register holds one.

## Step-by-Step

Independent step 1: Dwellings that verification established were not lived in by anyone registered there on 1 January 2026
1. Took the dwellings whose last call in `inspection_campaign_2026_visit_log.csv` found no registered person living there: 5,979 findings in Zahodna Slovenija and 4,882 in Vzhodna Slovenija, of which 230 and 195 are a second order on a dwelling already found. Striking every finding is the quick reading; the campaign report says its findings describe the day of the visit.
2. Joined each dwelling's households in `household_placement_20260112.csv` to their procedures in `residence_verification_procedures.csv` by household number: 335 and 287 dwellings had nobody registered at the reading, and 375 and 315 have a person who appeared or won an appeal, so the register stands.
3. For every person registered there, collected each dated record of the case: the decision's date from which the person was found not to live there, returned mail with the post's reason code and owner's notices in `residence_verification_referrals_items.csv`, statements and the occupants' moving-in date in the visit log, then read the dates against the start of 1 January 2026 as the settlement circular defines verification.
4. A dwelling comes off only when every registered person's records fall before that date. Cases with a later departure stand (1,552 and 1,201), as do cases dated only by the visit (1,149 and 923) and cases whose records disagree (260 and 184).
5. Result: dwellings that come off, Zahodna Slovenija 2,078 (1,990 to 2,140) and Vzhodna Slovenija 1,777 (1,723 to 1,830); found empty but left on or after the reference date, 1,552 (1,505 to 1,696) and 1,201 (1,165 to 1,295).

Independent step 2: Dwellings newly occupied and vacated on 1 January 2026 through postings made after the provisional reading
1. Took the registrations, deregistrations abroad and deaths with an event date before 1 January 2026 posted from 13 January to 30 November 2026: `CRP_postings_ue_eup_20260113_20261130.csv` with reversed postings dropped, the civil status batches posted after the reading and the foreigners' office batches in `foreigners_permanent_residence_batches_2026.xml`.
2. Placed each arriving household in a building part of `KN_deli_stavb_stanovanjski_20260112.csv`: the dwelling number on its posting, the only part at its address, a later counter record that supplies the dwelling number, or the only part at the address whose first-listed owner holds the consent key. A household none of these places stays at its address, as the circular requires.
3. The hurried method reads each posting alone, so a household with no dwelling number in a building of several dwellings opens nothing: 1,279 and 1,375 newly occupied and 1,136 and 1,141 vacated, outside both bands because the later counter records and the consenting owners' parts do place those households.
4. Counted a dwelling newly occupied where a placed household arrived and nobody was placed there at the reading, and vacated where every household placed there at the reading had gone before the reference date and no arriving household was placed in it.
5. Result: Zahodna Slovenija 2,082 newly occupied (2,020 to 2,144) and 1,002 vacated (946 to 1,032); Vzhodna Slovenija 1,725 newly occupied (1,673 to 1,777) and 1,094 vacated (1,061 to 1,127).

Independent step 3: Occupied dwellings of the housing stock on 1 January 2026 that the dwelling register lacked or still held after they left the stock
1. Took every record of a physical event to the stock dated before 1 January 2026: `KN_change_log_parts_20250101_20261130.csv` by event date, `completions_returns_2025.xlsx`, `municipal_decisions_use_change_demolition_2024_2026.csv`, the whole-dwelling units of `accommodation_establishments_register_20261130.csv` and the outstanding items of `settlement_2025_annex_stock_and_items.xlsx`, taking the records of one event once.
2. Set the gains against the register as read: a gained dwelling missing from the building parts is occupied where `addresses_registered_persons_no_dwelling_part_20260112.csv` holds registered persons at its address and dwelling number, or a late-posted arrival before the reference date has no part to go to.
3. Set the losses against the register as read: a part still in the frame with a household placed in it that was demolished, merged, changed to another use or let to tourists as a whole dwelling before the reference date comes out. Rooms let in a household's own dwelling do not.
4. The hurried method takes the cadastre as read for the stock and finds none of either, or reads the change log alone by event date (455 and 380 lacked, 35 and 25 out), leaving the returns, decisions, accommodation register and last year's outstanding items unread.
5. Result: occupied dwellings the register lacked, Zahodna Slovenija 1,278 (1,240 to 1,316) and Vzhodna Slovenija 1,134 (1,100 to 1,168); occupied dwellings it still held after they left the stock, 657 (637 to 677) and 353 (342 to 364).

Combine: the provisional counts of 340,509 and 372,659 less verification, plus and less the postings and the stock, plus the 47 and 29 dwellings taken off by verification that are booked once under stock, give settled counts of 340,179 and 372,323. At EUR 450 a dwelling less the advances on 94 per cent of the provisional count, the amount due is EUR 9,045,243 and EUR 9,910,593: classes 36 and 39. Either short route alone files classes 34 and 38 and both together 33 and 37. The nearest class limit is 101 dwellings away in Zahodna Slovenija and 199 in Vzhodna Slovenija, against a spread of 40 and 14 dwellings across the admitted placement forms.

## Alternative Answers / Paths

Valid routes:
1. Also place a household in the consenting owner's only part with nobody registered: 2,092 and 1,730 newly occupied, settled counts 340,189 and 372,328, classes 36 and 39.
2. Put an arrival within 30 days in the dwelling a household had just left at the address: 981 and 1,089 vacated, settled counts 340,200 and 372,328, classes 36 and 39.
3. The same with a 90 day match: 972 and 1,085 vacated, settled counts 340,209 and 372,332, classes 36 and 39.
4. Elimination and the 90 day match together: settled counts 340,219 and 372,337, classes 36 and 39.
5. Pair two records of one stock event within 90 or 365 days rather than 180, on the parcel only or on the parcel or the address: the occupied dwellings lacked and left stay at 1,278 and 1,134 and at 657 and 353, classes 36 and 39.
6. Show verification net of the dwellings booked under stock: 2,031 and 1,748 come off, inside the band, classes 36 and 39.

Tempting wrong approaches:
1. Read each late posting on its own, leaving every household posted without a dwelling number at its address: 1,279 and 1,375 newly occupied, 1,136 and 1,141 vacated, classes 34 and 38. Ruled out by the circular's sentence that a household is counted in the dwelling the registers taken together show it occupies: the later counter records and the consenting owners' only parts show it.
2. Take the cadastre as read for the provisional count as the housing stock, or its change log alone: no lacked or departed dwellings and classes 34 and 38, or 455 and 380 lacked and 35 and 25 out with the change log and classes 35 and 38. Ruled out by the circular's meaning of the stock (every dwelling standing and in housing use on the reference date, whatever the year it was built or changed, a whole dwelling let to tourists out from its registration) and by the returns, decisions, accommodation register and last year's outstanding items, which hold events the cadastre had not posted.
