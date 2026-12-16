# Half-announcers: which meals they enter, and where their time out of range sits

From: eda. To: frontier (loopeval). 2026-12-14. For the M3 candidate round, where people who announce about half
their meals set Loop Adaptive's dial.

**Answer.**
- **Clock hour and meal size decide what gets entered.** Pre-meal glucose and weekday/weekend barely matter.
- **Their TIR loss isn't concentrated after unentered meals.** The 4 h after an unentered meal hold 30% of their
  time out of range in 26% of their time. At equal meal size, those 4 h have the same TIR as after an entered meal.
- **Their lows mostly come from elsewhere.** The 4 h after an unentered meal hold 22% of their time below 70. t<70
  there is 2.24%, below their overall 2.62%. Their lows sit 4–8 h after a meal, entered meals most of all.

**Who.**
- Calibration people only: the held-out people in `natural-experiment-holdout.csv` are excluded.
- Meals are ice's labeler meals (`ice_e32`, `ice_v32`): rescue meals dropped, ≥ 20 g-eq of appearance.
- A half-announcer enters 35–65% of those meals: 159 people (107 e32, 52 pilot), 76,474 meals, 3.9 meals a day,
  median 53% entered.
- Unweighted. Person-bootstrap 95% CIs.
- Meal size is the labeler's appearance estimate, so an unentered meal's size is measured the same way as an entered
  one's.

## 1. What separates entered from unentered meals

Within-person model of the entered share, with person fixed effects. Each figure is in points against the reference
band.

| Signal | Effect | Before the meal? |
|---|---|---|
| Clock hour, against 00–05 | 05–10 **+32**, 10–14 **+46**, 14–17 **+38**, 17–21 **+44**, 21–24 **+20** | yes |
| Meal size, against 20–30 g-eq | 30–45 **+12**, 45–70 **+27**, 70+ **+39** | no |
| Hours since the last meal, against < 3 h | 3–6 h **+10**, 6 h+ **+12** | yes |
| IOB at onset, against < 0.5 U | 0.5–2 U **+10**, 2 U+ **+13** | yes |
| Glucose at onset, against < 100 | 100–140 −3, 140–180 −3, 180+ −3 | yes |
| 30-min trend before onset | within ±2 | yes |
| Weekend | −0.7 [−1.5, +0.2] | yes |
| Whether the previous meal was entered | 52% vs 53% entered | yes |

- **Raw shares.** 70+ g-eq meals are entered 83% of the time, 20–30 g-eq meals 36%. Meals at 00–05 are entered 11%
  of the time, 10–14 68%, 21–24 35%. A meal within 3 h of the last one is entered 43% of the time.
- **Glucose at onset.** Entered meals start a median 7 mg/dL lower within a person [3, 10].
- **IOB.** Higher IOB at onset goes with entering, but my untested guess is that much of that IOB is leftover meal insulin from earlier
  in the day.
- **Not a reliable trigger.** Pre-meal observables plus the person's own entered share predict entry on held-out
  people with AUC 0.72; the share alone gives 0.60. That is far from reliable enough to act on.
- **What a forecast-side candidate could key on.** A rise at an hour when this person usually doesn't enter meals:
  late evening, night, or soon after another meal.

## 2. Where their time out of range and their lows sit

Each reading is attributed to the latest meal (≥ 20 g-eq) before it. Overall TIR 73.0, t<70 2.62%.

| Context | Share of time | Share of time out of range | Share of time > 180 | Share of time < 70 | TIR | t<70 |
|---|---|---|---|---|---|---|
| 0–4 h after an unentered meal | 26% | 30% | 30% | 22% | 69.2 | 2.24 |
| 4–8 h after an unentered meal, no meal since | 12% | 8% | 7% | 13% | 83.2 | 2.76 |
| 0–4 h after an entered meal | 28% | 38% | 39% | 29% | 63.2 | 2.70 |
| 4–8 h after an entered meal, no meal since | 12% | 10% | 10% | 14% | 76.3 | 3.24 |
| 8 h+ since any meal | 22% | 14% | 14% | 22% | 82.7 | 2.56 |

- **Highs.** The 4 h after an entered meal are worse than after an unentered one, because entered meals are larger.
- **Equal size, equal TIR.** Matching on size, the 4-h TIR after onset is the same, and better at the
  smallest size:

  | Size (g-eq) | TIR after unentered | TIR after entered |
  |---|---|---|
  | 20–30 | 73.0 | 66.4 |
  | 30–45 | 65.6 | 64.5 |
  | 45–70 | 58.7 | 60.4 |
  | 70+ | 53.9 | 52.1 |

  Unentered meals peak later: 1.0–1.6 h against 0.8–1.1 h. So for these people, today's automation handles an
  unentered meal about as well as their own entry handles an entered one.
- **Lows.** They are over-represented 4–8 h after any meal, most of all after an entered one (3.24%). They are not
  concentrated after unentered meals.
- **What fixing unentered meals could recover.** Bringing unentered meals to entered-meal outcomes recovers little,
  since at equal size the two outcomes are already the same. The time out of range follows meal size and hour more
  than entry. All of this is association; only replay prices a dose (eda lesson 57).

**Caveat.** Some labeler "meals" at 00–05 are probably not meals: dawn rises and sensor or ICE artifacts. They are
mostly unentered, and they make the unentered meals look smaller and better.

**Evidence.**
- Script: `analysis/dist_views/half_announcers.py`.
  - Default run builds the tables; `--analyse` writes the summary.
  - `HALF_LO`, `HALF_HI` and `HALF_MIN_G` set the band and the size floor.
- Outputs: `runs/2026-12-14-half-announcers/`: meals.csv, people.csv, summary.txt.
