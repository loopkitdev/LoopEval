# Meal detection and fully closed loop: what the field does, ranked by evidence

*Research role, 2026-12-05, for the goal in `docs/GOALS.md`: a representative population above
70% TIR with no meal entries. Candidates mapped from this brief are handed to frontier in
`docs/handoffs/2026-12-05-frontier-meal-detection-candidates.md`. Labels: [pub] peer reviewed,
[label] FDA decision summary or user guide, [in silico], [community], [manufacturer],
[unverified]. The application to Loop is hypothesized throughout.*

## The answer

**No commercial system detects a missed meal and doses as if it had been announced.** They differ
in four things:

- how fast and how much they may add on a rise;
- whether a learned prior about the person's meals adds insulin;
- how much insulin on board (IOB) they credit;
- whether the forecast assumes the unexplained rise will continue.

Only oref's unannounced-meal mode (UAM) does the last. It is also the only design with outpatient
evidence of near-parity without announcement: CLOSE IT, −2.2 pp TIR [−6.2, +1.7], not
significantly different, 12 weeks. Every clinical detect-and-dose add-on gives +5 to +11 pp
post-meal TIR at most, none significant over 24 h. Its signal, the rise not explained by insulin, is
Loop's ICE residual. So the most promising levers for Loop act through the forecast, consistent with
the project's design principle:

- commit earlier on the ICE residual;
- per-person meal-time priors;
- the safety logic the UVA priming trials learned the hard way.

## Ranked by evidence

The rank is by strength of evidence that the method works *without* meal announcement, best first.

| # | Method | Signal | What it does on a rise | Reported effect without announcement | Evidence |
|---|---|---|---|---|---|
| 1 | **oref1 UAM + SMB** (OpenAPS, AAPS, Trio) | Deviation: observed rise minus the insulin-predicted change (= Loop's ICE residual) | Extends the deviation into the forecast, fading at its observed slope (or ⅓ of the rise slope) to zero within 3 h. Doses off the forecast's lowest point. Each micro-bolus = min(½ × insulin required, basal × maxUAMSMBBasalMinutes/60), every ≥3 min, with a low or zero temp, capped by max IOB. Without carbs it needs "SMB always" or "SMB at high BG"; skips SMBs on jumps above 20–40% of BG | CLOSE IT −2.2 pp vs announced, 24 h [pub, RCT, n=73]. Pancreas4ALL −2.3 pp, not significant, <54 0% [pub, camp RCT, n=16]. Pigs: AAPS 58% vs Loop 35% [pub, animal]. Community FCL about 87–90% [community, self-selected] | Highest |
| 2 | **MiniMed 780G** autocorrection | Sensor glucose; corrections once auto-basal is at its maximum | Correction up to every 5 min toward 120. Aggressiveness from target 100 and a short active insulin time (2 h; only bolus insulin credited). "Meal Detection" is marketing for this; the phrase is not in the FDA-filed user guide | −10.2 pp TIR unannounced vs announced, home phases, <54 lower [pub, industry, n=14]. 60 g missed bolus: 4-h TIR 52% vs 86% [pub, industry]. Days without boluses: 76.3% with 100/2 h vs 69.3% otherwise, an association between users [pub, industry, observational] | High (industry) |
| 3 | **UVA meal anticipation + Bolus Priming System** (RocketAP, DCLP6, BPS) | Meal probability from CGM; anticipation from ≥14 days of the person's history | Priming dose scaled by meal probability, ≤6% of TDD per meal, silenced 23:00–07:00, priming insulin left out of the controller's IOB. Anticipation ramps insulin about 2 h before an expected meal | FCL −9 pp vs HCL over 24 h; anticipation +5 post-meal (NS), 24 h unchanged, fewer lows when a meal comes late [pub, RCT, n=35]. BPS: iAUC −22% (p=0.047), daytime TIR +5 (NS), 3-h insulin unchanged: **the gain is timing, not amount** [pub, RCT, n=11]. **Misfires: 65 led to 8 lows; after the redesign, 8 misfires and no lows** [pub, full text] | Medium (inpatient) |
| 4 | **CamAPS FX / HX** | Adaptive MPC, 4-h prediction; learned overall, by time of day and after meals | Infusion changes only, no automatic boluses. Learns needs from repeatedly under-announced meals over days; nothing extra during the current meal | HX FCL vs pump + CGM: +13 pp, but absolute TIR 45–50% in poorly controlled people [pub, RCT]. SMASH simplified announcement: −0.6 pp, non-inferior [pub, RCT]. Missed bolus in children: worst of three systems [pub] | Medium |
| 5 | **Omnipod 5** SmartAdjust | 60-min prediction vs target, every 5 min | Micro-doses above an adaptive basal learned from total daily insulin. Cap set from TDI (value unpublished). No automatic boluses | Type 2 skipped bolus, ≥60 g: 4-h TIR 44% vs 55%, lows unchanged [label] | Medium (label) |
| 6 | **Control-IQ / Control-IQ+** | 30-min prediction | Above 180: 60% of a correction to 110, at most hourly, ≤6 U. Basal raised above 160 | Type 2 meal challenges: 4-h TIR 57 / 66 / 71% for no / half / full bolus [label] | Medium (label) |
| 7 | **Academic detect-and-dose** (GRID, McGill, OHSU neural net, Imperial, Valencia observers) | CGM rate of change, model residuals, disturbance estimates, trained classifiers | Fixed bolus (GRID, 75 g equivalent), carbs ÷ CR (McGill, Imperial), about 75% of a meal dose decaying 1%/min with user confirmation (OHSU) | OHSU: 4-h TAR −10.8 pp (significant), TIR +9.1 (NS) [pub, RCT, n≈10]. McGill: vs AP not significant [pub, n=11]. Others in silico | Low to medium |
| 8 | **iLet** | Adaptive controllers from body weight | Meals announced by type and "usual / more / less", with a learned partial priming dose; corrections ≤3 U | **No arm without announcement has been published** | — |
| 9 | **Adjuncts and faster insulin** (pramlintide, GLP-1, ultra-rapid insulin) | — | Change the meal or the insulin, not the algorithm | Faster insulin closes most of the gap in silico but not in clinic (Fiasp no gain; URLi +9.4, NS). Pramlintide failed non-inferiority twice, with nausea | Mixed; **replay cannot test these** |

**Detectors in general** (Ibrahim 2026, 69 studies): median sensitivity 88%, precision 93%,
detection 25–40 min after onset. Timeliness drives time above range; false positives drive lows,
and whether a false positive causes a low depends on the dose policy, not the detector. Real-life
false-positive rates run 1–1.4 a day against 0.1–0.5 in silico. The real triggers are rescue-carb
rebounds, CGM compression recoveries and morning rises. All three are in our replays, because rescue
carbs come through ICE.

**Unknowns no source publishes:** Omnipod 5's automated maximum, Control-IQ's basal ceiling and
whether its correction subtracts IOB, the 780G correction formula, CamAPS's limits, and the iLet
priming rule (the "75% of past post-meal insulin" figure is unverified).

## How the literature measures burden

- **Validated scales:**
  - PAID, DDS and T1-DDS; T1-DDS has an "eating distress" subscale, the closest to the meal task.
  - HFS-II and the hypoglycemia confidence scale for fear of lows; DTSQ for satisfaction.
  - INSPIRE, the only validated AID-specific measure. No "burden of AID" scale was found.
- **What FCL and simplified-announcement trials found:**
  - Interviews show clear relief: "mealtimes easier and less stressful", better sleep (CamAPS HX CLEAR).
  - Satisfaction is high on INSPIRE.
  - Distress and fear-of-lows scales mostly do not move in 8–15-week trials (CLEAR, SMASH, the semaglutide + AID trial, the BETTER registry).
  - Some burden moves elsewhere: post-meal highs, more snacking.
  - SMASH's simpler announcement did not reduce app interactions or boluses, and satisfaction did not rise.
- **Behavioral counts are the measurable burden metric**, and they can be computed from our data:
  - carb entries a day, meal and correction boluses a day, missed or late boluses a day;
  - published reference points: Control-IQ users kept 3.6–3.8 meal boluses a day after starting AID (Kovatchev 2022); youth averaged 2.2 missed or late meal boluses a day, each associated with −9.7 pp TIR (Laugesen 2024); iLet users announced 3.0 meals a day (pivotal), 2.1 a day in real-world youth at 12 months.
  - No FCL trial reports time on task.
- **For us:** the no-entry target sets the meal-entry count to zero by construction. The burden we can still measure is what remains: correction boluses, overrides and settings edits per day. A patient-reported claim would need a trial.

## Sources

Every reference above is checked or labeled in the research notes behind this brief
(`runs/2026-12-05-meal-detection-brief/`: `brief_commercial.md` with the FDA and user-guide
extracts, and `brief_academic.md` with its 23-row method table). Key ones:

- Ibrahim 2026, doi:10.1371/journal.pdig.0001492
- Wilkinson 2026 (CLOSE IT), doi:10.1177/15209156261423558
- Petruzelkova 2023 (Pancreas4ALL), doi:10.1089/dia.2022.0562
- Shalit 2023, doi:10.1089/dia.2023.0139
- Niu 2026, doi:10.2337/dc25-2124
- Garcia-Tirado 2023 (DCLP6), doi:10.2337/dc23-0119
- Moscoso-Vasquez 2025 (BPS), doi:10.1089/dia.2024.0315
- Mosquera-Lopez 2023 (OHSU), doi:10.1038/s41746-023-00783-1; Harvey 2014 (GRID), doi:10.1177/1932296814523881
- Boughton 2023 (CamAPS HX CLEAR), doi:10.2337/dc23-0728; Lakshman 2024, doi:10.1089/dia.2023.0394
- Laesser 2025 (SMASH), doi:10.1007/s00125-024-06319-w
- FDA decision summaries K241777 (Omnipod 5, type 2) and K243823 (Control-IQ+, type 2)
- oref0 `lib/determine-basal` and the Trio port
- Weissberg-Benchell 2019 (INSPIRE), doi:10.1111/dme.13930
- Kovatchev 2022, doi:10.2337/dc22-1217; Laugesen 2024, doi:10.1089/dia.2024.0022
