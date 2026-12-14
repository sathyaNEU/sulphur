Reviewed 298 resources
Recommendation. 3 of 5 candidate formulations qualify for 2027 type qualification: Alumina-Dense (R_sys=0.771367), Silicon-Nitride (R_sys=0.754693), and Zirconia-Core (R_sys=0.771270); Mullite-Fiber (0.580478) and Spinel-Matrix (0.488279) fail the 70.0% floor. Comparison is to the ratified 2026-12-15 rule, R_sys >= 0.700 (unrounded), with the 95.0 mm collar identity; three qualify and two do not.

Final answers.

How many, and which, clear the 70.0% survival floor? Three: Alumina-Dense, Silicon-Nitride, and Zirconia-Core qualify. Mullite-Fiber and Spinel-Matrix do not. This is carried identically in the recommendation column of every CSV row, on every workbook worksheet (cell A4), and in the Scorecard decision column; the Scorecard is the primary qualification table.

Formulation-level table. The requested CSV is vasteras_2027_qualification_summary.csv; it carries p_pore_60um, p_early_400h, nu_seam_gt45_per_m, the three survival factors, R_sys, margin, status, floor, and identity for each of the five (rows in the order Alumina-Dense, Zirconia-Core, Silicon-Nitride, Mullite-Fiber, Spinel-Matrix). The same figures are live formulas/values in the workbook Scorecard rows 8-12, with component inputs on the dedicated estimation sheets. All factors and scores below match those artifacts at the displayed precision:

Formulation	p_pore	p_early	nu_seam (m^-1)	R_pore	R_early	R_seam	R_sys	Margin (pp)	Decision/location
Alumina-Dense	0.121673	0.053721	0.785642	0.878327	0.946279	0.928081	0.771367	+7.136743	Qualifies; CSV row 2; Scorecard row 8
Zirconia-Core	0.134589	0.044972	0.727914	0.865411	0.955028	0.933185	0.771270	+7.127006	Qualifies; CSV row 3; Scorecard row 9
Silicon-Nitride	0.050466	0.049433	1.883827	0.949534	0.950567	0.836136	0.754693	+5.469312	Qualifies; CSV row 4; Scorecard row 10
Mullite-Fiber	0.023670	0.369487	0.618171	0.976330	0.630513	0.942965	0.580478	-11.952162	Does not qualify; CSV row 5; Scorecard row 11
Spinel-Matrix	0.047535	0.059229	6.390640	0.952465	0.940771	0.544923	0.488279	-21.172119	Does not qualify; CSV row 6; Scorecard row 12

Excel workbook contents requested. vasteras_2027_reliability_audit.xlsx carries: the Scorecard plus a bar chart of R_sys vs the floor on worksheet Scorecard; pore parameters/estimates on Pore Estimation rows 8-12; bushing bank statistics, Weibull k and lambda, and p_early on Bushing Estimation rows 8-12; seam gap rates, fitted Gamma lengths, severe-tail intensity and collar factor on Seam Estimation rows 8-12; the Corundum-Ref-2025 pore/bushing/seam checks on Reference Calibration; and input/exclude/unit reconciliation on Archive Reconciliation. Each estimation row also names its reference-lot calibration anchor.

Step-by-step process (archived excerpt from platform Response 1, 2026-12-13; cracked R202 Bach finite-thickness Beta/2-Beta-mixture MLE, R203 65-trip bench-clock CLT Weibull inversion, R204 Python forward MC strip-merging Gamma moment-matching; landed 3/5 exact call and 14/15 component rates in band).
