# Run triage, task34 architecture 2, 2026-12-11

**Verdict:** REDESIGN
**Runs:** run 1 saved (`runs/arch2_run1.md`, platform run on the cut at 38727be and e6aafa9's prompt). It filed the
golden's call, so the bar fails whatever a second run files.
**Score (in-house estimate on the v6 shape):** the call 15 of 15, step 1 25 of 25 (both district rates in band),
step 2 nil, step 3 nil, instruction following 10: about 50.

## The call

Run 1 moved Eastern district, Agri services and Online personal and kept Northern district, Trade business and Green,
the golden's set exactly.

## Loss map (run 1 figure against the golden and its band)

- Step 1, the district books (hard, the flood profile transported): made. Eastern 5.185 (5.275, 4.814 to 5.789),
  Northern 3.045 (3.107, 2.991 to 3.234). The run read the Northern profile by months since the event, scaled it on
  Eastern's first ten months and fitted the Northern tail (floor plus exponential), the golden's structure on sight.
- Step 2, the business books (hard, the dollar through each borrower's own trade): missed on both figures, above
  band, structure landed. Trade 4.417 (3.822, 3.459 to 4.080), Agri 3.767 (3.317, 2.875 to 3.647). The run rebuilt
  each customer's net foreign-currency share and fitted a lagged dollar response; its errors ran upward, away from
  Agri's line (2.643) and short of Trade's (4.710).
- Step 3, the young books (demanding, seasoning): missed on both figures, below band, the call held. Green 3.057
  (3.343, 3.243 to 3.443), Online 3.539 (3.669, 3.559 to 3.780; line 3.436). A mature book's hazard with a fitted
  book ratio; the vintage models that would have flipped Online were kept as sensitivities.

## Why the bar failed

The lines were priced against the naive shortcuts (a flood as a level shift, one book-wide dollar sensitivity, the
book's own first year). The run took none of them: its fitted routes landed between the shortcut and the golden, on
the golden's side of every line. Two architectures running, the careful run's own fitted routes reached the call.
A third architecture must put the call where the most rigorous standard route the pack affords lands across the line,
with errors of thirty per cent or more, not ten.

## Route

REDESIGN: architecture 3, a new draw in the same domain on new evidence and a new decision form; reflexes R134 to
R136 added to `precedents.json`.
