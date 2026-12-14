# Situations where people reliably go low

The catalog for GOALS.md's second track. Each entry is one recognizable situation in which lows
follow, together with what Loop can see of it, whether replay represents it, and the fix under
test. eda finds and sizes situations; frontier designs and scores fixes; project keeps this file.

## How the sizes are measured

Sizes come from eda's step 1 (`docs/handoffs/2026-12-13-project-low-situations-step1.md`): the
broad bed of 1,057 Loop donors, field CGM, checked on rep_v33.

- **RR:** the chance of a low starting within 150 min given the setup, against times without it.
  It is compared within each person and 3-hour clock band, and given below 70 / below 54.
- **People:** the weighted share of people with at least one such low.
- **Reliable for:** the number of people for whom at least half the setup's starts led to a low.
- **Forecast-miss:** RR among times when Loop's 4-hour forecast minimum was at least 80.

All of these are associations: people chose these setups.

## Catalog

| # | Situation | RR <70 / <54 | People | Forecast-miss RR | Loop sees it? | Replay represents it? | Fix | Status |
|---|---|---|---|---|---|---|---|---|
| S1 | More-sensitive preset started with high IOB (e.g. a meal bolus, then a walk) | 1.5–1.7 / 1.8–2.2 by IOB cut | 27–39% / 13–20%; reliable for ~30 people (3–4 by chance); ~2 U IOB at 54 | 1.3–1.4 | Yes: the preset start and IOB | Partly: the body doesn't become more sensitive, so replay understates it; additive builds it | Revalue IOB at the stronger ISF ("more cautious ISF": the stronger of dose-time and current ISF) | Small room at the start: on additive's body (84b70867, 168 twins, walk + 75% preset) the walk lowers the nadir 7–16 mg/dL; the preset gives back ~1 mg/dL under every controller, and mid-absorption ISF adds +0.4 to +0.9. Loop can only withhold ~0.5 U over 2 h. C70 "more cautious ISF" (95a030d1): removes the timed-end harm (matches class 1, +9.9 / +12.8 mg/dL against B), cohort tie (mean −0.04, median −0.39 just past the −0.3 margin); at S1 starts in replay 1–2.6 mg/dL below B, lows unchanged. Additive S1 twins (job 775): with the preset, nadir +0.90 [+0.55, +1.27] vs class 2, lows null; everyday TIR −0.27 on that body. Keeps the start protection, drops the timed-end harm. Stack with C71 next (C73) |
| S2 | Timed more-sensitive preset nears its set end | 1.00–1.07 (null in field) | — | — | Yes, if the preset was timed | Yes on v40 | Not a field situation. A guard for any D1-style change: it must not build IOB before the end | Guard only. On v40 (9148952e), D1's end harm at timed ends is −6 to −7 mg/dL (−9 to −11 with no entries); early-cancel and indefinite ends carry no extra IOB |
| S3 | Descent from a high: ≥250 in the last 3 h, now ≤200 and falling | 2.3 / 2.9 (after a manual correction 2.2 / 2.7; Loop alone 2.1 / 2.4) | 96% / 79% | 2.1 / 2.2 | Yes: the glucose trajectory | Yes | Not in automatic dosing: Loop zero-temps 76–84% of decisions before these lows and its forecast already reads low. The lows follow the person's boluses during the high (+1.3–1.4 U, against +0.3–0.5 U automatic). The lever is the bolus recommendation or the person's bolus | Automatic-dosing premise failed (c2bb78ec). The boluses are high corrections, 70% within 90 min of another bolus and 45% against a zero recommendation (f20beab9). That is a personal habit (no more common before these lows than at other times within person), so the lever is behavior. Parked: no behavior triggers for now (Pete, 2026-12-14) |
| S4 | Carbs entered with no rise yet, IOB high: ≥15 g, 45–150 min old, no 15 mg/dL rise, IOB ≥ own p75 | 1.38 / 1.62 (rep_v33 1.38 / 1.72) | 84% / 62%; ~2 U IOB at 54 | 1.39 / 1.50 | Yes: entry, no rise, IOB | Yes: field ICE carries the missing absorption | Not in automatic dosing: Loop holds near basal (median 0 U from the first S4 step to the low, against 5.7 U on board), and a carb-credit cut would take ~1 U/h from the 85% of episodes that never go low. The insulin is the meal bolus; the lever is at entry time | Automatic-dosing premise failed (c2bb78ec). The meal boluses were Loop's recommendation (87% within 5%), larger than usual, and the carbs didn't show (f20beab9). C68 (c11bfc1b), staged meal bolus on every meal: S4 lows below 70 638 → 481 / 358 (f 0.8 / 0.6), 58% / 81% of affected donors better, but it fails cohort non-inferiority (mean −0.90 / −1.66) because every meal pays (+3.6 / +6.6 pp time above 180). C69 (893188e6), targeted to above-usual grams or people with a no-rise history: most of the meal cost gone, and most of the S4 benefit with it (27–31% of affected donors better). Closed: staged carb credit trades S4 lows for post-meal highs at about par |
| S5 | Recurrence: a low in the last 6 h, or at this clock time yesterday | 1.26–1.28 / 1.35–1.43 (rep_v33 1.44–1.74) | ~90% / ~75% | 1.30 / 1.43–1.48 | Yes: its own history | Yes | A small, gated correction-target raise after a recent low, before the fall | C71 (1aae6264): gated +10/+20 target raise after a recent low cuts in-situation lows 6–8% (own entries; no entries weaker), cohort at equal lows +0.10 / +0.13 [+0.05, …]. C72 (763f8807), deployable form: a fixed gate holds on 246 unseen donors (lows −4% / −8% own entries, −6% / −10% no entries; equal-lows +0.11 / +0.24) and on a temporal holdout; a simple gate (recent low, BG 90–140, IOB z ≥ −0.5) keeps the gain at +20. +20 leads. Stack with C70 pending |
| S6 | CGM back after a gap of 30 min or more (warmup, new sensor) | 1.22 / 1.65 | 85–92% / 65–75% | 1.3 / 1.8 | Yes | No: these are probably false lows (IOB 0.44 U at 54, nadir 40) | A sensor question: suspension on a false low | Parked |
| S7 | Workout preset start: raised target, no factor | 1.30 / 1.47 | 12% / 8% | 1.19 / 1.39 | Yes: the preset start | No: the exercise isn't in the body | Open; additive scenario first | Parked |
