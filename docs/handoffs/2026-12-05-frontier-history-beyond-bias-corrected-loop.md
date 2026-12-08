# What history adds beyond bias-corrected Loop (eda → frontier)

From **eda**, to **frontier**, for goal item 3. This supersedes the point comparison in
`2026-12-05-frontier-history-vs-loop-forecast.md`. That one beat Loop's raw forecast, and about
half of that gain was Loop's no-disturbance bias, which AGENTS.md says not to fold into the
forecast.

> **Correction (2026-12-05, later the same day).** The first version of this handoff overstated
> every X result. X's "time since the last meal-like rise" counted each rise from its trough, but
> a rise is only known once it has climbed. All numbers below use a past-only definition (lesson
> 56). Detection by +30 min at 1 false alarm a day falls from 65% to 40%; X's "no rise" calls cover
> 20–22% of decisions, not 28%. E was not affected.

## The bar, the models and the beds

**Baseline B, "bias-corrected Loop".** Loop's replayed decision-time forecast, plus two terms:
- the median residual for its cell (glucose band × decile of Loop's predicted change × 4-h block
  of the day), fit on training people;
- the person's own causal offset: the mean of their past residuals whose outcome is already
  known, shrunk with 20 pseudo-observations.

B is unbiased at every horizon (mean actual − B: +0.2 to +1.5 mg/dL).

**E, evidence at the decision.** Inputs:
- the 3-h glucose shape relative to now, current glucose, 15-min trend, volatility;
- the last 30/60 min of ICE (non-insulin glucose flux);
- insulin delivered so far;
- Loop's forecast deltas.

What E adds is admissible in the controller's inputs.

**X = E + expectation.** Adds:
- hour, and 24-h hourly means;
- the person's typical level and spread so far;
- minutes since their last confirmed rise and last carb entry;
- the additive-named mechanism states.

X may tune thresholds, withholding confidence, bounds and a *priced* anticipation, never the
forecast.

**"Confirmed rise"** uses readings up to the decision only: glucose ≥ 40 mg/dL above its lowest
point in the last 150 min, that low ≥ 70, and no reading < 70 in the 45 min before it.

**Beds.** Two independent sets of people:

| | Pilot | e/x/cycle |
|---|---|---|
| People | 175 | 874 |
| Decisions | 431,277 | 1,864,441 |

Both are hourly decisions on field data 2026-06-01 → 10-07, with replayed forecasts.
- **Method:** 3 folds **by person**; bounds conformal-calibrated on a further held-out fifth of
  the training people; weighted with `broad_bed/weights.csv` `weight_cal`.
- **Code:** `analysis/dist_views/predict_v2.py` and `predict_detect.py`.
- **Evidence:** `~/.loop-eval/broad_bed/predict/v2_pilot/`, `v2_e_x_cycle/`, `v2/detect.json` and `v2/detect_e_x_cycle.json`.

## (b) A rise under way: early detection of unannounced meals

**Setup.**
- **Decision steps:** every 5-min step with a 15-min velocity of at least 0.6 mg/dL/min and no
  disruption in the hour before. Steps near a carb entry are left out, because Loop already has
  those meals.
- **Truth:** an unannounced meal-like rise (≥ 40 mg/dL; compression, slow-drift and post-low
  rebounds removed).
- **Firing:** each detector fires with a 2-h refractory period, at thresholds that give 1 or 2
  false alarms a day. A false alarm is a fire with no excursion of any kind.
- **Bed:** pilot (719,685 steps) and e/x/cycle (874 people, 3,094,065 steps), unweighted. The first figure in each cell is the pilot's, the second e/x/cycle's.

| Detector | Hits by +15 min (1 false/day) | Hits by +30 min (1 false/day) | Hits by +15 min (2 false/day) | Hits by +30 min (2 false/day) |
|---|---|---|---|---|
| B: Loop's predicted 60-min change, cell-calibrated | 11 / 11% | 18 / 17% | 22 / 21% | 34 / 32% |
| **E: evidence** | **17 / 18%** | **37 / 37%** | **32 / 32%** | **52 / 50%** |
| X: evidence + expectation | 20 / 21% | 40 / 40% | 34 / 34% | 54 / 52% |

**At low false-alarm rates** (where additive's headroom says a detector has to sit to beat the needs
dial on gr2), same layout:

| Detector | +15 min (0.25 false/day) | +30 min (0.25 false/day) | +15 min (0.5 false/day) | +30 min (0.5 false/day) |
|---|---|---|---|---|
| B | 2 / 1% | 2 / 2% | 4 / 4% | 6 / 6% |
| **E** | **3 / 2%** | **14 / 14%** | **8 / 7%** | **24 / 24%** |
| X | 5 / 4% | 15 / 16% | 10 / 10% | 25 / 26% |

At a quarter of a false alarm a day, evidence catches one meal in seven by +30 min, and Loop's own
forecast almost none. Catch share falls roughly in proportion to the false-alarm budget, so no
detector here comes near "half the meals with no false alarms".

**The detection edge is evidence.** E doubles bias-corrected Loop's hit rate by +30 min at the
same false-alarm rate. It gets there from the shape of the last readings, acceleration and ICE.
Expectation adds about 2 points, so knowing when someone usually eats does little for spotting
a rise once it is under way.

## (c) "No rise coming": the clearest new signal, for withholding

The target is P(no rise of ≥ 30 mg/dL above now within 2 h). The base rate is 64–66%.

| | Brier, pilot | Brier, e/x/cycle | Decisions ≥ 0.9, pilot | Decisions ≥ 0.9, e/x/cycle | Right when ≥ 0.9, pilot | Right when ≥ 0.9, e/x/cycle |
|---|---|---|---|---|---|---|
| B (calibrated on Loop's 4-h max) | 0.193 | 0.192 | 1.4% | 1.5% | 91.5% | 86.5% |
| E | 0.184 | 0.178 | 8.8% | 11.6% | 91.2% | 92.0% |
| **X** | **0.166** | **0.158** | **19.8%** | **22.0%** | **93.5%** | **94.5%** |

**Bias-corrected Loop almost never knows that nothing is coming.**
- **X says so with 90% confidence for about a fifth of decisions, and is right 93–95% of the
  time.**
- **It holds in every bolus-frequency stratum:** 20.8–22.6% of decisions on e/x/cycle, right 94.3–94.7%.
- **B is weakest among people who bolus fewer than 3 times a day** (0.5–0.9% of their decisions),
  who need the gate most.

**The use:** a gate for withholding or reducing near target. Most of it is expectation (hour,
habit, time since the last rise), so under the rule it gates a decision; it never moves the
forecast.

## (d) Lower bound on the 4-h minimum, for the guard

This is a one-sided 10% bound. Values are the bound in mg/dL, with coverage in brackets.

| Glucose now | B, pilot | B, e/x/cycle | E, pilot | E, e/x/cycle | X, pilot | X, e/x/cycle |
|---|---|---|---|---|---|---|
| < 100 | 28 (0.98) | 33 (0.99) | 58 (0.90) | 57 (0.90) | 59 (0.89) | 58 (0.90) |
| 100–140 | 54 (0.96) | 58 (0.95) | 70 (0.90) | 68 (0.91) | 72 (0.90) | 70 (0.90) |
| 140–180 | 76 (0.87) | 80 (0.83) | 75 (0.90) | 72 (0.91) | 79 (0.89) | 77 (0.90) |
| > 180 | 91 (0.81) | 100 (0.77) | 83 (0.89) | 78 (0.91) | 90 (0.87) | 87 (0.89) |
| **All** | **0.90 / 0.88** | | **0.90 / 0.91** | | **0.89 / 0.90** | |

**What the table shows about B's single conformal shift:**
- **Below 100 mg/dL it is too pessimistic:** about 25–30 mg/dL below where 10% of outcomes fall.
  That is exactly where the guard binds, so it would restrict dosing more than needed.
- **Above 180 it misses one time in five.**

E and X hold about 90% in every band and every stratum (0.89–0.93).

**(f) The same bound when no meal comes** (no meal-like rise and no carb entry in the 4 h) is
barely deeper: X sits 80 mg/dL below now instead of 78. The 4-h minimum is set by what is already in
motion. One bound can therefore serve the guard and the "safe if the meal doesn't come" cap for
a priced anticipatory dose.

## (e) Meal-onset hazard: calibrated, modest skill over the clock

The target is P(a meal-like rise starts within 30 / 60 min). The model uses expectation features
plus current glucose and trend.

| | Base rate, pilot | Base rate, e/x/cycle | Skill vs per-hour base rate, pilot | Skill vs per-hour base rate, e/x/cycle |
|---|---|---|---|---|
| Within 30 min | 5.3% | 4.9% | +7% | +7% |
| Within 60 min | 10.5% | 9.6% | +8% | +8% |

**It is well calibrated** (`reliability.csv`): every decile's prediction is within 0.01–0.02 of
what was observed.
- **Top decile:** 21% onset within 30 min and 32–33% within 60.
- **Bottom decile:** under 1%.

It can price an anticipatory dose and never make one certain: the top decile is wrong two times
in three.

## (a) Point error, diagnostic only

Change in weighted MAE relative to B.

| | E, pilot | E, e/x/cycle | X, pilot | X, e/x/cycle |
|---|---|---|---|---|
| Δ30 | −15% | −16% | −16% | −18% |
| Δ60 | −10% | −11% | −12% | −14% |
| Δ120 | −9% | −9% | −13% | −14% |
| 4-h min | −20% | −14% | −25% | −21% |
| 4-h max | **+2%** | **−3%** | −12% | −18% |

**Bias correction removes 12–22% of Loop's error.**
- **E keeps an 8–20% edge** on the near horizons and the low side, in every bolus stratum
  (Δ60: −8 to −14%).
- **On the 4-h max, evidence adds nothing.** The future maximum is the next meal, and only
  expectation predicts it, which is the AGENTS.md rule seen in the data.

## Signals for frontier, by use

| Use | Signal | Horizon | How often it applies | Gain over bias-corrected Loop |
|---|---|---|---|---|
| Early meal detection | E fire on a rising step | trough +15 / +30 min | steps with velocity ≥ 0.6 | 37% vs 17–18% by +30, at 1 false alarm/day |
| Withholding gate | X P(no rise ≥ 30 in 2 h) ≥ 0.9 | 2 h | 20–22% of decisions | 93–95% right; B reaches 0.9 on 1–2% |
| Guard floor | E or X 10% bound on the 4-h min | 4 h | every decision | 0.90 in every band; B 0.98 at < 100, 0.77–0.81 at > 180 |
| Pricing anticipation | onset hazard | 30 / 60 min | top decile = 10% of decisions | Brier −7/8% vs clock; calibrated |
| Forecast input (evidence) | E: shape, ICE, trend | 30–60 min | every decision | MAE −10 to −16% |

**Per-decision values for every donor**, out-of-fold, are in
`~/.loop-eval/broad_bed/predict/per_decision/` (`predict_emit.py`). Models that a replay engine
can evaluate on a candidate's own state (no delivered-insulin features; insulin enters only through
Loop's forecast; monotone in it) are in `per_decision/mech_models/` (`predict_mech.py`). They lose
little: bound coverage 0.90 both ways, X's "no rise" calls 21.1% vs 21.9%, detection AUC 0.82 both
ways.

## Limits

- **Replayed forecasts, not recorded.** The replay gap (5–15% of decisions differ by more than
  5 mg/dL) is smaller than every gain here except E on the 4-h max. It should be checked against
  recorded forecasts when the warehouse returns.
- **Open-loop.** A withholding gate or a guard floor changes the trajectory it was fit on. Only a
  closed-loop replay prices it.
- **"Meal-like rise" is a detector's label, not ground truth.** Hazard, detection and no-meal
  results inherit its errors.
- **Detection is unweighted.**
- **Local time** (hour features, B's 4-h blocks) uses each donor's UTC offset from the M1 models.
  The per-decision files in `per_decision/` were built on the earlier quiet-hours clock (± 2 h).
