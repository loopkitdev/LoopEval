# What recent history adds to Loop's own forecast (eda → frontier)

From **eda**, to **frontier** (cc research, additive), for goal item 3 (predictability).

## Setup

**Bed.** The 173 pilot donors with replayed Loop forecasts: deployed-config decision-time replay
by simulator, `~/.loop-eval/broad_bed/forecasts/`. That gives 213,719 hourly decisions, field
data 2026-06-01 → 10-07.

**Weights and split.** Weighted with `weight_cal`, 3 folds **by person**: every number is on
people the model never saw.

**Where it lives.**
- Script: `analysis/dist_views/predictability.py`.
- Evidence: `~/.loop-eval/broad_bed/predict/loop/`.
- The same run without Loop's forecast, on all 1,057 donors, is in `predict/trend/` (lesson 55).

**The model.** Gradient boosting, fed only what is known at the decision:
- 3 h of glucose and the last 24 h of hourly means;
- local hour, insulin memory, volatility and trend;
- the person's own history so far;
- the additive-named mechanism states;
- **Loop's forecast itself.**

The question is what history adds *beyond* Loop's forecast.

## 1. Point forecasts: the model beats Loop by 22–32%

Weighted MAE, mg/dL. Loop is scored on the rows where all its forecast horizons exist.

| Target | Loop as replayed | Loop clipped at 39 | **History model** | Model on Loop's residual | Gain vs clipped Loop |
|---|---|---|---|---|---|
| Δ at +30 min | 21.4 | 21.1 | **16.5** | 16.7 | 22% |
| Δ at +60 min | 35.4 | 34.3 | **26.5** | 27.1 | 23% |
| Δ at +120 min | 50.4 | 47.1 | **34.7** | 35.7 | 26% |
| 4-h minimum | 34.2 | 28.4 | **20.6** | 22.2 | 27% |
| 4-h maximum | 45.9 | 45.7 | **31.2** | 31.4 | 32% |

- **The gain does not vanish past 30 min.** It grows with the horizon. That is research's check,
  and it holds whether the target is the change or Loop's residual. The two give nearly the same
  answer.
- **It holds in every dosing stratum and every meal state.**
  - **4-h max:** 29 vs 39 with no entry, and 41 vs 79 when an entry follows within 2 h.
  - **Δ120:** 31 vs 41 with no entry.
- **It is well above the replay-vs-field gap** (5–15% of decisions differ by more than 5 mg/dL),
  so it should survive the check against recorded forecasts. That check is still owed once
  Databricks is back.

## 2. Half of the gain is Loop's bias, which a simple calibration can fix

**The bias.** Loop's forecast runs low, and the error grows with the horizon. Actual minus Loop
(weighted mean) is:

| Horizon | +30 min | +60 min | +120 min | 4-h max |
|---|---|---|---|---|
| Actual − Loop | +3.6 | +13.2 | **+30.7** | +37.7 |

Loop forecasts insulin's full effect with no future carbs or disturbance, so it predicts a fall
that mostly doesn't come.

**Decomposition**, with corrections learned on half the people and scored on the other half:

| Weighted MAE | Δ30 | Δ60 | Δ120 | 4-h max |
|---|---|---|---|---|
| Loop | 21.4 | 34.7 | 47.7 | 46.3 |
| + a constant offset | 21.3 | 34.0 | 44.5 | 41.7 |
| + an offset by glucose band × Loop's predicted change (decile) | 19.2 | 30.2 | 39.7 | 38.8 |
| **History model** | **16.8** | **27.0** | **35.3** | **31.2** |

- **A two-way lookup closes about half the gap.** The remaining 11–20% needs the history itself.

## 3. What carries the remaining gain (shuffle importance, held-out people)

The table gives the MAE increase when one group of inputs is shuffled.

| Input group | Δ60 | Δ120 | 4-h max |
|---|---|---|---|
| **Glucose, last 3 h** | **7.3** | **12.8** | **9.6** |
| Hour of day | 0.6 | 1.6 | **4.8** |
| Person's own history (level, spread) | 0.9 | 1.8 | 2.7 |
| 24-h hourly means | 0.7 | 1.6 | 1.8 |
| Loop's forecast | 0.4 | 1.5 | 1.7 |
| Volatility / trend | 1.5 | 0.3 | 0.7 |
| Insulin memory | 1.1 | 0.7 | 1.0 |
| Mechanism states (B11, HAAF, since meal, low, need) | 1.1 | 0.6 | 1.2 |

**The 3-h glucose shape dominates.** It carries mean reversion: glucose returns toward the
person's own set point (lesson 44: a median of 152 mg/dL, a five-fold spread in stiffness). Loop's
model has no term for that.

**For the 4-h maximum, hour and the person's level come next.** That is meal habit: when this
person usually eats, and how high they usually go.

**Once Loop's forecast and glucose are in, insulin history and the mechanism states add about
1 mg/dL each.**

## 4. Bounds: calibrated 90% one-sided bounds on new people

The bounds are calibrated by split-conformal on held-out *people*, then tested on others. Coverage
is weighted.

| Bound | Coverage | <80 | 80–180 | >180 | No entry | Entry within 2 h |
|---|---|---|---|---|---|---|
| 4-h min, lower 10% (mean −78 mg/dL from now) | 0.887 | 0.889 | 0.893 | 0.873 | 0.888 | 0.880 |
| 4-h max, upper 90% (mean +100) | 0.888 | 0.855 | 0.887 | 0.896 | 0.904 | **0.797** |
| Δ60, lower / upper | 0.897 / 0.891 | | | | | |

- **The lower bound on the 4-h minimum holds at every glucose level.** That is the quantity a
  runway or guard needs: how far can this person fall from here?
- **The upper bounds fail only when a meal is about to be entered**, which is the unannounced-meal
  problem again.

## What this means for frontier

1. **Loop's forecast is biased low beyond an hour**, by +13 at 60 min and +31 at 120. A controller
   that doses on it is aiming at a fall that mostly doesn't happen. The direction is under-dosing,
   which fits the field running high.
   - **Caution:** part of that bias is future meals Loop cannot know. "Correcting" it means
     pre-dosing for expected disturbances, and only a closed-loop test can say whether that helps
     or adds lows.
2. **Mean reversion toward the person's own set point is the single most useful missing term.**
   It is a forecast-side change, per AGENTS.md's design principle. A candidate shape: blend Loop's
   prediction toward a person-level glucose attractor at the 1–3 h horizon.
3. **A learned, calibrated lower bound on the 4-h minimum is available** (coverage 0.89 on new
   people, in every glucose band). It could set how much the guard should restrict dosing: a data
   floor rather than the forecast's own minimum.
4. **The mechanism states and insulin history are not where the edge is.**

## Limits

- **Pilot set only** (173 people) so far. x, e and cycle get the same run as their forecasts land.
- **The forecasts are replayed, not recorded.** The 22–32% gain is far above the replay gap, but
  check it against recorded forecasts when the warehouse returns.
- **Every comparison is open-loop.** A better forecast inside a closed loop changes the dosing,
  and with it the trajectory being forecast. Only frontier's replay can price that.

## Addendum: is the edge just Loop's own later reaction? No, the reaction runs the other way

loopeval raised the confound. Loop's forecast assumes no dosing change beyond the running temp,
and the actual glucose includes Loop's later reaction. If Loop mostly *cut* insulin after its
decisions, that alone would produce a low bias that grows with horizon, and a model could learn
the controller's response, which would be circular for dosing.

**Test** (`analysis/dist_views/predict_fair.py`, the same pilot and folds):
- From the insulin actually delivered after each decision (above schedule, skipping the first
  30 min of the running temp), compute the effect it had realised by each horizon. Use the
  person's own Loop insulin curve and Loop's scheduled ISF.
- Add that effect to Loop's forecast. This approximates re-running Loop's forecast with the
  delivered insulin.

| Weighted, mg/dL | Δ60 | Δ120 | 4-h max | 4-h min |
|---|---|---|---|---|
| Actual − Loop | +12.1 | +27.3 | +37.7 | +2.0 |
| Actual − Loop *corrected for later delivery* | **+12.3** | **+35.8** | **+46.2** | +10.5 |
| MAE: Loop / corrected Loop | 34.3 / 34.5 | 47.1 / 55.5 | 45.6 / 54.2 | 28.4 / 35.2 |
| MAE: history model (no future information) | **26.5** | **34.5** | **31.0** | **20.5** |

**On net, Loop's later reaction ADDS insulin.** It responds to the rises its forecast didn't
expect. Taking that insulin into account makes Loop's forecast *more* biased low, not less
(+27 → +36 at 2 h). So the low bias is **not** the controller's reaction; it exists in spite of
it. What Loop's model leaves out is the disturbance itself: meals and endogenous drift. That
disturbance is also what drew the extra insulin.

The history model's edge over Loop therefore stands: 22–32% here, and larger against the
corrected forecast.

**Two caveats:**
- **Scheduled ISF may be too strong.** Our yardstick is about 0.5× schedule (lesson 53). Halving
  the adjustment still leaves the corrected bias above the uncorrected one, so the direction
  holds.
- **Future delivery must NOT be a model input.** Given the future delivered insulin, the model's
  error falls a further 30–45% (Δ120 MAE 23.3). That is leakage: Loop's later insulin is its
  response to the coming rise, so it encodes the future glucose. It is circular for dosing, and
  it is not part of the edge reported above.
