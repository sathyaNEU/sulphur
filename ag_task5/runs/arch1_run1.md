# ag_task5 v1 Platform Run 1 (Archived 2026-12-08)

Status: ARCHIVED (v1 retired; Run 1 cracked all 3 v1 mechanisms in 26m and nailed 6/7 desks, landing GIPP-REG at 17.80 vs 18.0 only by omitting desk fixed effect).

Summary of Run 1 response (26m):
- Recommendation: Split BEND-LIN (23.33) and BALL-COR (23.29); Targeted Stagger MEL-EAST (15.40), MEL-WEST (14.41), GEEL-COR (14.64), GIPP-REG (17.80, band 17.80-18.68); Routine ALBU-FRT (4.98).
- Step 1 cracked: Fitted LOESS gateway latency on pings + manual ATP implied latencies, then deconvolved lognormal human response with right-censoring at 12.0s AUTO_SUPPRESS -> BEND-LIN steady 16.95/1,000 h (golden 17.09).
- Step 2 cracked: Fitted nonlinear Poisson with desk rates and 3-desk multiplier m3=1.1826 on 960 amalgamated night blocks -> BALL-COR night 15.68/1,000 h (golden 15.01).
- Step 3 cracked: Fitted pooled logistic regression on backward rotation + swap transitions -> GIPP-REG handover 13.28/1,000 h (golden 16.55; noted desk fixed effect +0.508 p=0.013 and set aside).
