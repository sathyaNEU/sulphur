# ag_task12 architecture 8: run triage (Response 1)

Date: 2026-12-12. Source: `runs/arch8_run1.md` (platform Response 1, pasted by the author). Single response.

## Verdict

**REDESIGN.** Response 1 reached the golden call (Approve `CORE_DISC`, net CAD 10.161M against golden CAD 10.132M,
inside band) and made all three independent steps. No step held. Fair counterfactual: about 100/100 (call 15, three
steps 75, instruction following 10). Architecture 8 is spent; the Laurentian Canada factoring world is spent with it
(architectures 6 to 8).

## Final Recommendation

- Golden: Approve Core Invoice Discounting (CAD 10.132M, CAD 5.00M hurdle). Run 1: Approve `CORE_DISC` at CAD 10.161M. **Made.**

## Independent steps

- **Step 1: FY28 net collectible fee yield (unmetered dilution).** Run 1: **made.** It aggregated lockbox wires to 864
  desk-month cells, built the residual shortfall (face less cash, logged disputes, memos and rebates) and recovered the
  portfolio rates by face-denominated OLS without intercept, then selected the specification by term sheet section 6.1
  held-out error across three splits. Reflex `R176`.
- **Step 2: FY28 funded carrying charge (lagged anchor contagion).** Run 1: **made.** It screened all 18 anchors at lags
  0 to 5 per book; error collapsed at the true lag and anchor pair (21 bps against 150 bps elsewhere), and it projected
  with REALIZED then SCHEDULED_REFI_WALL stress at the right offsets. Reflex `R177`.
- **Step 3: FY28 expected retained stop-loss ECL (support effect, L135).** Run 1: **made.** It fitted a Gamma-Gamma pool
  frailty model by pooled MLE, validated it on held-out pool size 8 and priced the tranche at the contractual block by
  quadrature with a Monte Carlo cross-check. It disclosed the independent-pool stitching reading (L135's losing route)
  as the alternative that flips to Pass and rejected it on section 5.1 and 6.1. L135 is now defeated 1-for-3. Reflex `R178`.

## Why it failed

1. Term sheet section 6.1 ("lower held-out error governs choice among supported specifications") handed a selection
   rule, and in every step the true model won the obvious horse race among the solver's natural candidates.
2. Each step's correct model class sat inside the natural candidate set (OLS on a residual, a lag screen, a frailty
   MLE); none needed a covariate built from a second file the solver had reason to dismiss, and none had a forward
   regime the history could not reveal.
3. The losses that held elsewhere (L130, L136, L137, L140, L141) all needed a constructed cross-file signal whose sign
   differs across units, or a filed forward condition that amplifies a misspecification invisible in history.

## Route

REDESIGN to architecture 9: new world, new decision form, three new open lessons each needing a cross-file construction
or a structural insight outside the natural candidate set, held-out criterion filed so the golden wins it only when
the constructed covariate is included.
