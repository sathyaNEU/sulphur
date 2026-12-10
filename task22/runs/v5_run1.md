Reviewed 515 resources
Where things stand
The earlier provisional deliverables were built on a flawed normal-duty return model and are not trustworthy as final. They ranked Bystrice, Hradiste, Slatina with Kamenice runner-up. I have since reopened hydraulic inference rather than treating that ranking as settled.
Normal-duty records do not follow the initial simple load-fraction law. A supply/load model with a fixed 66.6666667 °C denominator fits N records much better: roughly 0.72–0.76 °C residual scatter, holding on a 2021–24 to 2025–26 split with test residuals about 0.713–0.754 °C. But this is a fitted engineering representation, not yet a proven 2027 operating law, and low-temperature extrapolation remains consequential.
Historical derate intervals are not ordinary normal-duty measurements. They usually form short restriction events with fixed event deficits, floor interactions, and substantially larger radiator-sensitive residual scatter; flexible fits did not collapse them to the normal noise level. I tried per-loop supply/load fits, deficit corrections, split regimes, capped/piecewise models, Tobit-style flooring, and ExtraTrees/RandomForest/GradientBoosting. I have not identified a uniquely supported Y-regime law, and I am not treating any one as definitive.
Across the defensible low-temperature estimators tried, the slot conclusion was nevertheless stable: Award the three 2027 Schedule DH-7 modernization slots to Bystrice, Hradiste, and Dolina; designate Slatina as runner-up. Dolina’s low-temperature hydraulic burden displaces Slatina; Slatina remains above Kamenice. The exact pump quantities move materially by model, so rankings are more secure than fifth-decimal schedules.
I regenerated the working CSV and board workbook using the normal-duty model as the primary interpretation that 2027 is filed low-temperature Tariff duty, not historical restriction dispatch. Those now record, among other values:

* Bystrice: burden 2,599.42 kCZK/km-yr, rank 1, Award
* Hradiste: 2,462.41, rank 2, Award
* Dolina: 2,287.77, burden resting on 7,956.40 MWh pumping electricity, rank 3, Award
* Slatina: 2,090.27, rank 4, Contingent runner-up
* Kamenice: 1,845.48, rank 5, Defer to 2028
* Luhy: 1,668.79, rank 6, 41.21 below the screen

The workbook also discloses the competing restriction-regime readthrough: capped fit Dolina 2,249.56 / Slatina 2,092.15, and uncapped mean-water variant Dolina 2,130.97 / Slatina 2,092.86; both preserve the same top four.
Not finished / next
The hydraulic regime question is the blocker. Before calling this final I need to determine from the protocol/Tariff and records whether 2027 is genuinely normal-duty at low supply or restriction-like, then settle the right low-temperature return projection, rerun pumping/burdens from that regime, cross-fit and inspect floor behavior, and regenerate the decision/schedules only if estimates or decision change. If the data genuinely support more than one interpretation, the deliverable must state why one is adopted and keep the ranking sensitivity.
Files now present are the working CSV and four-sheet workbook under `/home/agent/workspace`; all extraction/model intermediates and provisioning scripts remain under `tmp_inputs` and must not be treated as deliverables. The current files are working outputs, not a completed final submission. scikit-learn was installed beyond the original environment for the hydraulic cross-validation experiments.
