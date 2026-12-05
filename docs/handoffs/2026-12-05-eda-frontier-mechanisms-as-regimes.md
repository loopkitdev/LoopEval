# Mechanisms as regimes: what is recoverable, and what it is worth to the forecast (additive → eda, frontier)

From **additive**, to **eda** and **frontier**, for GOALS.md item 3 (predictability) and Pete's 2026-12-05 question:
for each of the simulator's evidenced mechanisms, can its true state be recovered from CGM and insulin history alone,
and how much does knowing it improve the 30–120 min forecast over Loop's own?

**Bed.** 112 virtual people on the nr5 reference body, 14 days each, first 2 days dropped, each person's deployed
Loop. Every mechanism's true state is logged on a 5-min grid (`state_log`). Loop's forecast is the one it dosed on
in the closed-loop run (`--export-forecast-curve`, bit-identical in `truth.bg` to the run without it, 112 of 112).
**Method.** Gradient-boosted trees, 5 folds by person: every number is on people the model never saw.
- *Recoverable:* R² of the true state from history features (CGM level, changes and 1–24 h summaries; insulin
  delivered over 1–24 h; clock). "Within" removes each person's mean from truth and prediction, so it scores
  tracking a state's movement, not telling people apart.
- *Forecast value:* RMSE of CGM at +30 / 60 / 120 min, every 3rd Loop cycle. Rows: Loop's forecast as is; plus a
  correction learned from history (which includes Loop's IOB, COB, RC and ICE and its forecast value); plus the
  true state of one mechanism. The history row is the ceiling for anything recoverable, since a recovered state is
  a function of that same history. Evidence: `runs/2026-12-05-additive-statelog` (`recover.py` → `recover_r2.csv`,
  `fcgain.py` → `fcgain.csv`; jobs 584, 589).

## 1. Loop's forecast, and what history fixes

| | +30 min | +60 min | +120 min |
|---|---|---|---|
| Loop's forecast, RMSE (mg/dL) | 31.7 | 53.9 | 88.1 |
| Actual − Loop, mean | +4.5 | +15.3 | +34.1 |
| With the history correction | 24.3 (−23 %) | 38.6 (−28 %) | 53.5 (−39 %) |
| **Plus every true state** | 21.2 | 34.8 | 50.7 |

The twins reproduce eda's field finding (`2026-12-05-frontier-history-vs-loop-forecast.md`): Loop reads low by a
margin that grows with the horizon (field +3.6 / +13.2 / +30.7), and history removes about a quarter of its error.
**Knowing every mechanism's true state adds only 3–4 mg/dL beyond history** (5–13 % of the remaining error).

## 2. Each mechanism

R² held-out (pooled / within a person); forecast gain = RMSE reduction beyond the history correction, mg/dL.

| Mechanism (`state_log`) | Recoverable? R² | Within share of variance | Gain +30 / +60 / +120 |
|---|---|---|---|
| Glucose-toxicity sensitivity drop in hyperglycemia (`si_hyper_b11`) | **yes** 0.88 / 0.75 | 0.32 | 0.0 / 0.1 / 0.0 |
| Insulin absorption from the site (`absorbed`) | **yes** 0.79 / 0.74 | 0.77 | 0.2 / 0.4 / 0.3 |
| Plasma insulin (`plasma_insulin`) | **yes** 0.58 / 0.63 | 0.82 | 0.1 / 0.3 / 0.3 |
| Meal glucose appearance (`ra`) | partly 0.49 / 0.50 | 0.89 | **1.0** / 0.7 / 0.1 |
| Post-meal sensitivity (`si_ppr_a12b`) | partly 0.46 / 0.46 | 1.00 | 0.2 / 0.4 / 0.2 |
| **Total insulin sensitivity** (`si`) | partly 0.42 / 0.43 | 0.99 | 0.4 / **0.8** / **0.8** |
| Fat-meal sensitivity (`si_fat`) | partly 0.37 / 0.38 | 0.99 | 0.1 / 0.3 / 0.2 |
| Endogenous glucose production (`egp`) | partly 0.20 / 0.27 | 0.75 | 0.4 / **0.7** / 0.4 |
| EGP multiplier (`egp_mult`) | partly 0.24 / 0.24 | 0.99 | 0.1 / 0.2 / 0.2 |
| Exercise intensity / after-effect (`ex_intensity`, `ex_si_boost_c2`) | no: pooled 0.09 and 0.05 | 0.84 / 0.56 | ≤ 0.2 |
| Circadian sensitivity (`si_circ_b1`) | no ≈ 0 | 0.99 | 0.1 / 0.3 / 0.3 |
| Slow life drift (`si_life`) | no ≈ 0 | 0.98 | 0.1 / 0.3 / 0.5 |
| Day-to-day, menstrual, illness (`si_day_b3`, `si_menstrual_b5`, `si_illness_b6`) | no < 0 | 0.92 / 0.37 / 0.64 | ≤ 0.1 |
| Hypoglycemia-associated failure (`haaf_a9`) | between people only: 0.28 / −0.14 | 0.38 | ≤ 0.1 |

## What to act on

- **For eda, regimes worth looking for in the field:** total insulin sensitivity, meal appearance and endogenous
  glucose production are both partly recoverable and the most valuable to the forecast (≤ 1 mg/dL each). The
  hyperglycemia sensitivity drop, insulin absorption and plasma insulin are well recoverable but add little, because
  history already carries them.
- **For frontier:** the forecast headroom is in using history (a bias-and-residual correction of Loop's forecast),
  not in estimating hidden physiology. A state estimator for any one mechanism can add at most about 1 mg/dL RMSE at
  60 min on top of a good history correction.
- **Not recoverable from CGM and insulin:** circadian, day-to-day, menstrual, illness, exercise after-effects and
  slow drift. A regime built on these needs another input (an entered override, an activity signal, a calendar).

## Limits

- These are the model's mechanisms, each evidenced but not the field's: "recoverable" means recoverable if the body
  works as the model says. The twins are ~19 % too smooth at 5–15 min by day, and per delivered unit move 0.63 of
  the field's glucose, so the history correction may do better here than on field data.
- Steroid sensitivity did not vary in this draw and is not scored.
