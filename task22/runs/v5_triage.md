# task22 architecture 5 (v5): triage of platform response 1

Read in the main thread on 2026-12-10 from `runs/v5_run1.md` (single response). The platform's score and the
response's CSV were not supplied, so each step is read from the burdens the response reports, with each loop's three
step figures bounded by its bands.

## The call

| | Golden | Response 1 |
|---|---|---|
| Three slots | Bystrice, Hradiste, Dolina | Bystrice, Hradiste, Dolina |
| Runner-up | Kamenice (1,808.48) | Slatina (2,090.27; golden 1,634.80, under the 1,710 screen) |

## Independent steps

| Step | Made or missed | Evidence |
|---|---|---|
| Step 1, 2027 trunk conductive loss (S1) | Made | Bystrice burden 2,599.42 against 2,524.59; the drought-year trunk level (33,580 GJ) would put it near 1,246. Kamenice (+1,373 GJ of heat at most), Luhy (+1,580) and Dolina (+684 after its pumping) fit inside their trunk bands |
| Step 2, 2027 pumping electricity (S2) | Made | Dolina 7,956.40 MWh inside 7,262.23 to 7,992.93; the normal-regime route gives about 2,422. The response's first draft missed it ("ranked Bystrice, Hradiste, Slatina with Kamenice runner-up") and it repaired it from its own residuals |
| Step 3, 2027 valve bypass loss (S3) | Missed | Slatina +455.47 kCZK/km-yr (about +16,100 GJ of heat), flat across the response's three hydraulic variants (2,090.27, 2,092.15, 2,092.86) while Dolina moves 157, so the miss is not in pumping; with Slatina's step 1 and 2 figures at their band tops its bypass is still at least 38,591 GJ against a 25,038 top. Hradiste +154.93 leaves at least one of its step figures out of band, most likely the bypass near 46,900 to 48,000 GJ against a 45,146 top. Slatina and Hradiste carry 83 per cent of the golden's step 3 heat |

First wrong step: Step 3 on Slatina. The text never discusses valve bypass, so its class cannot be read from the
response. Score: owed; on core.py's pricing one hard step lost earns about 60, and per-loop grading of step 3 would
give back more. The response calls its files "working outputs, not a completed final submission".

## Route

REDESIGN at the author's word (2026-12-10): one hard step missed is level 3 whatever the score, so the build cannot
clear the bar or the review's "only one hard step". Steps 1 and 2 go to `precedents.json` as reflexes R130 and R131.
No stump block is written for v5, which is not submitted.

What the redesign carries from this run:
- Steps 1 and 2 each shipped their own check: the history showed the mechanism in plain sight (the drought against a
  30-year hydrology archive; the pinch in derate half-days and in normal-duty residuals) and held-out years scored the
  fitted correction. The response fitted both at full strength and back-tested them. A replacement step needs a
  correction that nothing shipped can score.
- Step 3 held because Slatina's 2027 figure rides on a forward process (its 2027 brass-to-ceramic conversion wave)
  that the history shows only in part.
- Step 3's miss moved only the runner-up, because the overstated loops were Slatina (below the slots) and Hradiste
  (already in them). The redesigned call should move with each hard step's miss, or with any two.
- Watch: the response's uncapped mean-water variant puts Dolina's pumping near 6,890 MWh, under step 2's 7,262 floor
  (the call unchanged).
