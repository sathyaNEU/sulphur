I made concrete progress rather than stopping at planning. No deliverable XLSX/CSV has been generated yet; the analysis artifacts are under .work/ (final_circuit_metrics.csv, rec_assignments.csv, *_groups.py, submodel.py, sdt2_search.py). No final spreadsheet/schema has been built.

Current decision: place ASH1 and MSF2 on the 2027 worst-performing-circuit list; do not place PNC1, CNG1, CNG2, or any other circuit. This rests on SAIDI >300 after excluding declared MEDs: ASH1 417.0218 (608,851.90 CM / 1,460) and MSF2 376.5213 (323,808.30 CM / 860), versus PNC1 276.1801 (325,892.50 CM / 1,180).

Reconciled current-year metrics (final revision, declared-MED exclusion)
Circuit	Denom	Breaker CM / SAIDI	F/XF CM / SAIDI	REC events / CM / SAIDI	Total CM / SAIDI
ASH1	1,460	448,753.60 / 307.3655	117,324.77 / 80.3594	4 / 42,773.53 / 29.2969	608,851.90 / 417.0218
MSF2	860	159,274.07 / 185.2024	68,724.88 / 79.9127	6 / 95,809.35 / 111.4062	323,808.30 / 376.5213
PNC1	1,180	0 / 0	75,857.13 / 64.2857	9 / 250,035.37 / 211.8944	325,892.50 / 276.1801
CNG1	980	0 / 0	74,716.57 / 76.2414	14 / 142,694.87 / 145.6070	217,411.43 / 221.8484
CNG2	1,240	121,308.77 / 97.8297	79,035.93 / 63.7387	5 / 68,576.62 / 55.3037	268,921.32 / 216.8720
TKC2	780	0 / 0	125,408.03 / 160.7795	4 / 23,863.80 / 30.5946	149,271.83 / 191.3741
ASH2	1,120	85,609.13 / 76.4367	71,301.47 / 63.6620	1 / 53,055.90 / 47.3713	209,966.50 / 187.4701
SDT2	1,040	83,647.85 / 80.4306	73,081.02 / 70.2702	3 / 34,595.23 / 33.2646	191,324.10 / 183.9655
TKC1	1,210	0 / 0	78,020.05 / 64.4794	7 / 97,034.63 / 80.1939	175,054.68 / 144.6733
SDT1	1,320	0 / 0	133,236.60 / 100.9368	3 / 56,152.23 / 42.5396	189,388.83 / 143.4764
MSF1	1,380	0 / 0	71,026.37 / 51.4684	5 / 123,243.72 / 89.3070	194,270.08 / 140.7754
PNC2	940	0 / 0	57,773.83 / 61.4615	1 / 11,325.95 / 12.0489	69,099.78 / 73.5104
The assigned REC event set exactly matches all 62 current-year nonMED UNPL recloser tickets, with no missing/extra events.

New work and validation
MSF2: R2 A=130/B=40/C=101; R1 A=208/B=81/C=233 (F47326, 2 services, unassigned; F90061/F54917/F26753 tentatively A via 25-01334). Current R1: 25-02637 C, 26-01583 A (single call, weak), 26-02192 C; R2: 26-00884 A+B=170, 26-01318 C, 26-01828 C. Caller signature is largely pure (26-02192 80/81 C). This is the key newly resolved list member. Sensitivity from plausible flips is only several SAIDI minutes, far below the 76.52 margin.
ASH1: R2 A=89/B=66/C=95; R1 A=295/B=203/C=186. Current: 26-00256 B, 26-01631 C, 26-01653 A final rev 2, 26-02174 B. Retains dec 25 ASH1/ASH2 normal-circuit splitting logic.
ASH2: R2 A=268/B=50/C=39; R1 A=501/B=183/C=139. 26-00656 is A (115 A/1 C callers).
MSF1: R2 A=86/B=153/C=152; R1 A=261/B=380/C=282. 26-00117 is balanced all-phase (A 24/86=.279, B 53/153=.346, C 45/152=.296), not a partial; others pure. F58277 (6) tentatively C, only ~0.34 SAIDI effect.
PNC2/SDT1: PNC2 R1 C=219 for 26-00930. SDT1 R1 A=249/B=174/C=304; 26-00240 C, 26-01152 B; 26-01388 is only one B caller (if C=69 instead, +2,190.93 CM / +1.66 SAIDI), immaterial.
SDT2: subset-likelihood partition at stray r=.02 supports R2 A=221, B/H=39 (F41755 included), C/G=46 (F46217 included). 25-02879 is 16/16 A; 26-00283 is A+B=260 (C only one F27639 caller), 26-00927 is C/G (7 G, 1 A); MED 26-02005 is G/C. Alternatives for 26-00283: all=306 +2,231.0 CM / 2.1452 SAIDI; A-only=221 −1,891.5 / 1.8188. F41755/F46217 split and F35075/F53597/F75101 assignments are less certain.
TKC1: model favors R2 A=238, B=56, C=63 with both F30798/F32650 in C over alternatives (both-C vs 32650-in-B only ~0.69 log-likelihood). R1 A=411/B=135/C=115; F81240 strongly A. Current metrics as table. TKC2: R1 A=42/B=47/C=141; 26-00056 B, 26-01425 C, 26-01996 A; R2 26-00896 A=30.
PNC1 sensitivity quantified: 26-00817 B+C=428 gives 276.1801; A+B=676 would give 303.4251 (358,041.57 CM) and all=758 312.4335 (368,671.50). Caller shares make A+B/all untenable: B31/346=8.96%, C13/82=15.85%, A2/330=.61%; all-phase should show roughly 34 A callers, not 2. Nested section-02 groups also exactly stable at stray rates .01–.03.
A caller-by-event audit across stored partitions (excluding incomplete CNG2 map) gave 1,770/1,788 = 98.99% caller agreement with assignments, but this is not independent validation—assignments were largely derived from those calls, so do not quote it as predictive confidence. Single-caller events 26-00593 (CNG1 C), 26-01583 (MSF2 A), 26-01170 (PNC1 C has 2), 26-01388 (SDT1 B) are low-information.

Assumptions still open: reopened tickets’ service-specific restoration vs final revision for all (current uses final revision); phase inference has no unit ground truth; MSF2/CNG/SDT ambiguities noted; customer-minutes charged to normally fed circuit relies on prior section-splitting code.

Next step is to turn this into the actual deliverables: validate/annotate tentative assumptions and sensitivity, build conformed event rows (including breaker sections/revisions), then produce the required spreadsheet leading with the two-circuit list and a CSV, and verify them. If you want a different delivery contract, this is the point to specify it; otherwise I can proceed on that basis.
