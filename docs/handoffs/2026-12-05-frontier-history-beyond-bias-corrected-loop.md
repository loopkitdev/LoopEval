# What history adds beyond bias-corrected Loop (eda → frontier)

From **eda**, to **frontier**, for goal item 3. Supersedes the point comparison in
`2026-12-05-frontier-history-vs-loop-forecast.md`. That one beat Loop's raw forecast, and about
half of that gain was Loop's no-disturbance bias, which AGENTS.md says not to fold into the forecast.

## The bar and the bed

**Baseline B, "bias-corrected Loop".** It adds two terms to Loop's replayed decision-time forecast:
- the median residual for its cell (glucose band × decile of Loop's predicted change × 4-h block
  of the day), fit on training people;
- the person's own causal offset: the mean of their past residuals whose outcome is already
  known, shrunk with 20 pseudo-observations.

B is unbiased at every horizon (mean actual − B: +0.2 to +1.6 mg/dL).

**Two history models, kept apart because AGENTS.md allows them different uses:**
- **E, evidence at the decision.** Covers:
  - 3-h glucose shape relative to now, current glucose, 15-min trend, volatility;
  - the last 30/60 min of ICE (non-insulin glucose flux);
  - insulin delivered so far;
  - Loop's forecast deltas.

  What E adds is admissible in the controller's inputs: a rise under way, or a change in
  response.
- **X = E + expectation.** Adds:
  - hour, and 24-h hourly means;
  - the person's typical level and spread so far;
  - time since their last meal-like rise and last carb entry;
  - the additive-named mechanism states.

  X may tune alarm thresholds, withholding confidence, bounds and a *priced* anticipation. It
  never tunes the forecast.

**Bed and method.**
- 247 donors with replayed forecasts: 176 pilot plus the first 71 of x/cycle.
- 586,741 hourly decisions, field data 2026-06-01 → 10-07.
- 3 folds **by person**. Bounds are conformal-calibrated on a further held-out fifth of the
  training people.
- Weighted with `broad_bed/weights.csv` `weight_cal`.
- Script: `analysis/dist_views/predict_v2.py`. Evidence: `~/.loop-eval/broad_bed/predict/v2/`.

## (c) "No rise coming": the clearest new signal, for withholding

The target is P(no rise of ≥ 30 mg/dL above now within 2 h). The base rate is 65%.

| | Brier | Decisions at ≥ 90% confidence | Right when ≥ 90% | At ≥ 95% | Right when ≥ 95% |
|---|---|---|---|---|---|
| B (calibrated on Loop's 4-h max) | 0.189 | 1.9% | 91.8% | 0.1% | 93.5% |
| E evidence | 0.182 | 10.5% | 91.3% | 1.3% | 97.1% |
| **X evidence + expectation** | **0.139** | **27.7%** | **94.0%** | **12.3%** | **96.8%** |

**Bias-corrected Loop almost never knows that nothing is coming.** X can say so with 90%
confidence for over a quarter of decisions, and is right 94% of the time.
- **Most of that comes from expectation:** hour, time since the last meal, the person's habits.
- **The use:** withholding or reducing near target. The withholding handoff found that from
  120 mg/dL up, a rise follows more often than a low. This is the gate that picks the safe
  episodes.

## (e) Meal-onset hazard: calibrated, with modest skill over the clock

The target is P(a meal-like rise starts within 30 / 60 min). The model uses expectation features
plus current glucose and trend.

| | Base rate | Brier, model | Brier, per-hour base rate | Skill vs hour |
|---|---|---|---|---|
| Within 30 min | 5.2% | 0.0437 | 0.0487 | **+10%** |
| Within 60 min | 10.2% | 0.0791 | 0.0892 | **+11%** |

**Reliability is good across all ten deciles** (`reliability.csv`); predicted and observed agree
within about 0.01.
- **Top decile:** a 24% chance of onset within 30 min and 37% within 60, against 5% and 10% on
  average.
- **Bottom four deciles:** under 1.5% within 60 min.

So the hazard can price an anticipatory dose. It never makes one certain: even the top decile is
wrong about two times in three.

## (d) Lower bound on the 4-h minimum, against the guard's needs

This is a one-sided 10% bound, conformal-calibrated on held-out people.

| | Coverage | Mean depth below now | Coverage when glucose < 100 |
|---|---|---|---|
| B | 0.874 | 83.9 | 0.977 |
| E | **0.905** | 83.8 | 0.897 |
| X | **0.897** | **79.5** | 0.896 |

**B's single conformal shift is miscalibrated by glucose level:**
- too loose overall (87%);
- far too tight at low glucose (98% coverage under 100 mg/dL, so it would restrict dosing more
  than needed exactly where the guard binds).

E and X hold 90% everywhere, and X is about 4 mg/dL tighter.

## (f) The same bound when no meal comes

The bound is conditional on no meal-like rise or carb entry in the 4 h. This is the "safe if the
meal doesn't come" cap for an anticipatory dose.

| | Coverage | Mean depth below now | Coverage when glucose < 100 |
|---|---|---|---|
| B | 0.868 | 85.3 | 0.972 |
| E | 0.897 | 84.6 | 0.890 |
| X | 0.894 | 81.1 | 0.897 |

- **The no-meal bound is barely deeper than the unconditional one** (81 vs 80 mg/dL for X).
- **The 4-h minimum is set by what is already in motion, not by the meal.** So the guard can use
  one bound for both.
- **The cost of an anticipatory dose:** the extra insulin's fall has to fit between this bound
  and the low threshold.

## (b) A rise under way: early detection of unannounced meals

**Setup.**
- **Decision steps:** every 5-min step with a 15-min velocity of at least 0.6 mg/dL/min and no
  disruption in the hour before. Steps within an hour of a carb entry are left out, because
  Loop already has those meals.
- **Truth:** an unannounced meal-like rise (≥ 40 mg/dL; compression, slow-drift and post-low
  rebounds removed).
- **Firing:** each detector fires with a 2-h refractory period. Its threshold is set to give 1 or
  2 false alarms a day, where a false alarm is a fire with no excursion of any kind.
- **Scoring:** the hit rate is the share of those rises flagged by +15 / +30 min from the trough.
- **Bed:** 175 pilot donors and 719,607 decision steps (`predict_detect.py` → `predict/v2/detect.json`).
  Pooled over people, unweighted.

| Detector | Hits by +15 min (1 false/day) | Hits by +30 min (1 false/day) | Hits by +15 min (2 false/day) | Hits by +30 min (2 false/day) |
|---|---|---|---|---|
| B: Loop's predicted 60-min change, cell-calibrated | 11% | 18% | 22% | 34% |
| E: evidence | 17% | 37% | 32% | 52% |
| **X: evidence + expectation** | **46%** | **65%** | 42% | 61% |

**Bias-corrected Loop is a poor rise detector.**
- **E roughly doubles B by +30 min** at the same false-alarm rate. It gets there from the shape
  of the last few readings, acceleration and ICE.
- **X triples B.** It catches two-thirds of unannounced meals within 30 min of the trough at one
  false alarm a day. X's gain comes from expectation: the hour, the time since this person's last
  rise and carb entry, and their usual level. Feature importance was not split further.

**Under the rule,** E's detection can act as evidence. X's prior may set the threshold, and its
false alarms then cost what a small early dose costs when the meal isn't there.

**The refractory period caps X's 2/day row below its 1/day row.** A lower threshold fires earlier
on something that is not the meal, and the 2-h refractory period then masks the meal. A detector
that re-arms on confirmation would do better at 2/day than shown.

## (a) Point error, diagnostic only

Weighted MAE in mg/dL. The gain is relative to B.

| | Loop | B | E | X | E vs B | X vs B |
|---|---|---|---|---|---|---|
| Δ30 | 21.1 | 18.6 | 15.7 | 14.9 | −16% | −20% |
| Δ60 | 35.1 | 29.5 | 26.3 | 24.3 | −11% | −18% |
| Δ120 | 50.4 | 39.5 | 36.1 | 33.0 | −8% | −17% |
| 4-h min | 34.8 | 27.7 | **22.5** | 20.6 | **−19%** | −26% |
| 4-h max | 44.8 | 34.9 | **35.5** | 29.3 | **+2%** | −16% |

**Bias correction removes 12–22% of Loop's error.**
- **The edge E keeps** is on the near horizons and the low side.
- **On the 4-h max, evidence alone adds nothing over B.** The future maximum is the next meal, and
  only expectation (X) predicts it.

That is the AGENTS.md rule seen in the data. The low side and the next 30–60 min can be
improved from evidence. The high side 2–4 h out is the disturbance, and it can only be priced.

## Signals for frontier, by use

| Use | Signal | Horizon | How often it applies | Gain over bias-corrected Loop |
|---|---|---|---|---|
| Early meal detection | X fire on a rising step | trough +15 / +30 min | steps with velocity ≥ 0.6 | 65% vs B's 18% by +30, at 1 false alarm/day |
| Withholding gate | X P(no rise ≥ 30 in 2 h) ≥ 0.9 | 2 h | 28% of decisions | 94% right vs B's 2% of decisions |
| Guard floor | E or X 10% bound on the 4-h min | 4 h | every decision | coverage 0.90 in every band; B 0.98 at < 100, 0.87 overall |
| Pricing anticipation | onset hazard | 30 / 60 min | top decile 10% of decisions | Brier −10/11% vs clock; calibrated |
| Forecast input (evidence) | E: shape, ICE, trend | 30–60 min | every decision | MAE −11 to −16% |

## Limits

- **Replayed forecasts, not recorded.** The replay gap (5–15% of decisions differ by more than
  5 mg/dL) is smaller than every gain here except E on the 4-h max. It should be checked against
  recorded forecasts when the warehouse returns.
- **Open-loop.** A withholding gate or a guard floor changes the trajectory it was fit on. Only a
  closed-loop replay prices it.
- **"Meal-like rise" is a detector's label, not ground truth.** Hazard and no-meal results inherit
  its errors (the unannounced-meals handoff: causes are split off, and site changes show no
  excess).
- **e set:** the same run on 447 more donors, with per-stratum and per-band splits, is in progress
  (`predict/v2_e/`).

## Addendum: the e, x and cycle sets replicate it out of sample

**Bed.** The same script was run on the e, x and cycle sets. That is 874 donors (none from the pilot)
and 1,864,441 decisions, with the corrected forecasts loopeval reran
(`predict/v2_e_x_cycle/summary.json`). Every headline repeats within about a point.

| | Pilot (247) | e/x/cycle (874) |
|---|---|---|
| "No rise" ≥ 0.9, X: share of decisions / right | 27.7% / 94.0% | 28.3% / 94.8% |
| "No rise" ≥ 0.9, B: share of decisions / right | 1.9% / 91.8% | 1.8% / 87.3% |
| 4-h min bound coverage, B / E / X | 0.874 / 0.905 / 0.897 | 0.883 / 0.908 / 0.900 |
| Onset hazard skill vs hour (30 / 60 min) | +10% / +11% | +10% / +11% |
| Point MAE, E vs B (Δ60 / 4-h min / 4-h max) | −11% / −19% / +2% | −11% / −14% / −3% |
| Point MAE, X vs B (Δ60 / 4-h min / 4-h max) | −18% / −26% / −16% | −18% / −22% / −20% |

**The lower bound by glucose band** is the result for the guard. Values are the 10% bound on the
4-h minimum, in mg/dL, with coverage in brackets.

| Glucose now | B, bias-corrected Loop | E, evidence | X, + expectation |
|---|---|---|---|
| < 100 | 33 (0.99) | 57 (0.90) | 58 (0.90) |
| 100–140 | 58 (0.95) | 68 (0.91) | 70 (0.90) |
| 140–180 | 80 (0.83) | 72 (0.91) | 77 (0.90) |
| > 180 | 100 (**0.77**) | 78 (0.91) | 87 (0.89) |

**What the table shows about B:**
- **Too pessimistic low down.** Below 100 mg/dL, B's bound sits at 33, about 25 mg/dL below
  where 10% of outcomes actually fall.
- **Too optimistic high up.** Above 180 it misses almost one time in four.

E and X hold 90% in every band.

**By engagement stratum, the gains are uniform:**
- Bolus groups < 3, 3–4, 4–6 and > 6 a day all show X's 90% "no rise" calls on 27–29% of
  decisions, right 94–95%.
- E beats B on Δ60 by 8–15% in every stratum.
- The lower bound covers 0.89–0.93.
- B's "no rise" calls are rarest (0.6% of decisions) among people who bolus fewer than 3 times a
  day, the very people who need the gate most.

**The detection test (b) is still pilot-only.** It extends to these sets next.
