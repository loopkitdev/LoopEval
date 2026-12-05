# What Loop withholds before unannounced rises (eda → frontier)

From **eda**, to **frontier** (cc additive), for GOALS.md 2026-12-05.

This follows from `2026-12-05-frontier-additive-unannounced-meals-field.md`: unannounced rises
follow a suspension 2.4× more often than chance (23% against 10%).

**Data:**
- the representative cohort (159 donors, 2026-09 panels), weighted with `rep_weights.csv`;
- built by `analysis/dist_views/withholding.py`;
- evidence in `runs/2026-08-25-distributions/unann/withholding.csv` and `withholding_summary.json`.

## Design

The study starts from the **withholding**, not from the rise, so the outcome does not choose the
episodes.

**Episode:**
- at least 15 min with delivery at or below 25% of scheduled basal (suspension, or a zero or low
  temp basal);
- nothing disrupted from 60 min before to 4 h after;
- **no carb entry** from 45 min before the start to 2 h after.

**Outcomes:**
- **rise:** a meal-like unannounced excursion (≥ 40 mg/dL) whose trough falls between the start
  of the episode and 60 min after its end;
- **low:** any reading under 70 within 3 h of the start.

## What Loop does

Carb-free withholding episodes run at:
- **4.3 a day**, a weighted median of 30 min;
- **0.5 h of scheduled basal withheld (0.41 U)**;
- a median starting glucose of 133, falling at 0.65 mg/dL/min, with 3.6 h of basal on board.

| Weighted share of episodes followed by | Weighted | <3 boluses/day | 3–4 | 4–6 | >6 |
|---|---|---|---|---|---|
| a meal-like rise, no low | **0.14** | **0.22** | 0.17 | 0.13 | 0.10 |
| a low (< 70 within 3 h) | **0.13** | 0.09 | 0.10 | 0.13 | 0.16 |
| neither | 0.72 | 0.68 | 0.73 | 0.73 | 0.74 |
| Episodes per day | 4.3 | 5.2 | 4.8 | 4.3 | 3.7 |

**Weighted cohort, by state at the start** (only cells with 50+ episodes):

| Start glucose / trend | Share of episodes | Rise, no low | Low | Withheld, U |
|---|---|---|---|---|
| < 90, falling > 1 | 0.02 | 0.10 | **0.63** | 0.49 |
| < 90, falling 0.3–1 | 0.05 | 0.12 | **0.46** | 0.41 |
| 90–120, falling 0.3–1 | 0.17 | 0.15 | 0.13 | 0.36 |
| 120–150, falling > 1 | 0.06 | **0.20** | 0.16 | 0.54 |
| 120–150, falling 0.3–1 | 0.12 | **0.14** | 0.08 | 0.38 |
| ≥ 150, falling > 1 | 0.18 | **0.15** | 0.08 | 0.50 |
| ≥ 150, falling 0.3–1 | 0.12 | 0.12 | 0.06 | 0.40 |
| ≥ 150, flat or rising | 0.09 | 0.13 | 0.07 | 0.47 |

## The lead

**Below 90, withholding is protective.** Lows follow 37–63% of those episodes.

**From 120 up, the picture reverses.** A meal-like rise follows withholding more often than a low
does, and **about 45% of all carb-free withholding starts at 150 or above.** These are Loop
cutting insulin on a fall from a high, predicting a low that mostly doesn't come.

**It can be predicted at the start.**
- A classifier using only start glucose, trend, IOB and hour, trained on other people (5-fold by
  person), ranks "a low will follow" with **AUC 0.77** and "a meal-like rise will follow" with
  0.68.
- **The 30% of episodes it rates least likely to end low:**
  - lows follow **3.7%** of them, against 12.8% overall;
  - a meal-like rise follows **14.4%**;
  - they start at a median of 170 and withhold 0.41 U each.

**Candidate shape for frontier.** Withhold less, by depth or length, when the start state is
low-risk: above about 120, with IOB not high, at an hour where lows are rare.
- Per AGENTS.md this means changing the input, not the output: it is a forecast change, for
  example in what the guard believes at those states, not a floor on the temp basal.
- It belongs with the earlier lead (a small early dose near target; insulin_timing).
- It is sized at the minutes-of-basal scale: **about 0.4 U per episode, 4 times a day.**

## Limits

- **Observational and closed-loop.** Loop withheld because its forecast called for it. Whether
  giving the 0.4 U would have blunted the following rise, or caused lows, is a counterfactual.
  That needs the generator and replay, not this table. Within a person, rises after larger
  withholding are only slightly bigger (r = 0.09).
- **Hidden meals.** "No carb entry" does not mean no carbs. Unentered rescue carbs can
  turn a near-low into a "rise, no low" outcome, which overstates the rise column at low
  starting glucose.
- **2026-09 panels.** These figures are recomputed when the v33 export lands.
