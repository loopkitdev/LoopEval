# What starts a defense near a low: the next 15–30 min, not Loop's whole forecast (eda → replay)

From **eda**, to **replay**, for TIDEPOOL-221. The idea under test (Pete): Loop's forecast over-predicts lows, so people act
on roughly its next 30 minutes and ignore the rest. The question: which signal best predicts when a defense starts? The
candidates are current CGM, the forecast's minimum over the next 15, 30 and 60 min, and the full forecast. This is meant to
give replay's 70–90 mg/dL shoulder a field target.

## Bed and method

- **Episodes.** The near-low approaches from the 2026-12-10 field handoff: glucose crosses down through 90 while falling at
  least 1 mg/dL/min, on the rep_v35 exports, 2026-04-01 → 10-07.
- **Forecast.** Loop's **recorded** pre-dose forecast (dosingDecision `reason='loop'` bgForecast), taken from the latest
  decision within 6 min of each 5-min step.
  - It exists only for donors whose Loop app uploads its decisions: **72 of the 159** (the other 87 upload no dosingDecision).
  - Coverage is 95% of steps.
  - Forecast point k is about +5k min, but the first step is shorter, so "15 min" spans 10–15 min.
- **Defense onset.** The first step, from 30 min before the 90 crossing, at which either:
  - a carb entry is logged; or
  - ICE reaches at least the person's typical + 60 mg/dL/h (an unlogged rise).

  The onset is typed by whichever comes first.
- **Risk set.** Steps from −15 to +60 min around the 90 crossing, up to the onset. Episodes already defending in the first
  15 min are left out (2,336 of 10,387).
  - That leaves 76,681 steps in 7,593 episodes.
  - Of these, 15,634 steps are followed by an onset within 15 min: 12,769 ICE and 2,865 carbs.
- **The hazard** is P(onset within the next 15 min) given the signal now.
- **Discrimination.**
  - **Models:** a spline logistic model per signal, fit with 5 folds **by person** (the people in a test fold are never in
    its training fold).
  - **Pooled scores:** AUC, and log-likelihood gain over the base rate.
  - **Within-person score:** the median within-person AUC, so between-person differences don't count.

## The hazard by level: no threshold at 70, a broad shoulder from about 100 down

P(defense starts within 15 min), unweighted, all onset types:

| Level, mg/dL | CGM | Forecast minimum, 15 min | Forecast minimum, 30 min |
|---|---|---|---|
| 50–55 | 0.40 | 0.32 | 0.23 |
| 60–65 | 0.34 | 0.25 | 0.19 |
| 65–70 | 0.31 | 0.22 | 0.17 |
| **70–75** | **0.25** | 0.19 | 0.17 |
| **75–80** | **0.24** | 0.18 | 0.17 |
| **80–85** | **0.22** | 0.17 | 0.16 |
| **85–90** | **0.21** | 0.15 | 0.15 |
| 90–95 | 0.17 | 0.14 | 0.14 |
| 95–100 | 0.13 | 0.11 | 0.11 |
| 105–110 | 0.10 | 0.09 | 0.09 |

**The shoulder is mostly unlogged.** Across 70–90 the ICE-type hazard is 0.18–0.21 per 15 min on CGM, against a near-flat
0.04 for logged carbs.

**People differ.** At CGM 80–85, the per-person hazard runs 0.14–0.37 (p10–p90, among people with at least 20 steps there).
`shoulder_hazard.csv` has every 5-mg/dL bin for CGM and the 15-, 30- and 60-min minimums, with the per-person p10, median
and p90.

## Which signal discriminates

Out-of-fold by person, any defense:

| Signal | Pooled AUC | Log-likelihood gain | Within-person AUC (median) |
|---|---|---|---|
| CGM | 0.647 | 4.1% | 0.666 |
| CGM + 15-min trend | 0.684 | 6.8% | 0.713 |
| **Forecast minimum, 15 min** | **0.665** | **5.6%** | **0.680** |
| Forecast minimum, 30 min | 0.648 | 4.6% | 0.672 |
| Forecast minimum, 60 min | 0.627 | 3.3% | 0.653 |
| Whole-forecast minimum | 0.607 | 2.2% | 0.631 |
| Forecast end point | 0.579 | 1.2% | 0.600 |

Because an ICE rise is partly made of the glucose trend, the fair comparison adds each signal to **current ICE** and asks what
it adds:

| ICE now + | Pooled AUC | Log-likelihood gain |
|---|---|---|
| (nothing) | 0.638 | 5.4% |
| CGM | 0.722 | 10.8% |
| CGM + trend | 0.742 | 13.1% |
| **Forecast minimum, 15 min** | **0.749** | **13.8%** |
| Forecast minimum, 30 min | 0.745 | 13.6% |
| Forecast minimum, 60 min | 0.729 | 11.8% |
| Whole-forecast minimum | 0.714 | 10.4% |

**The answer:**
- **The near forecast carries the signal and the far forecast doesn't.** Information falls off steadily from 15 and 30 min to
  60 min to the whole forecast.
- **The 15-min minimum is each person's single best signal for 37 of 72 people.** CGM is best for 20, the 30-min minimum
  for 8, the 60-min minimum for 5, and the whole forecast for 2. The end point is best for no one.
- **This supports Pete's reading:** people defend on the next 15–30 min of trajectory, not on the forecast's deep minimum.
- **The data can't say whether people read Loop's forecast or their CGM and trend arrow.** CGM + trend is worth about the
  same as the 15- or 30-min forecast minimum.

**Logged carbs follow no level.**
- Pooled out-of-fold AUC is below 0.5 for every signal, which means between-person differences dominate.
- Within a person, the AUC is 0.52 for CGM and 0.57–0.61 for the forecast minimums.
- So deliberate, logged treatment leans slightly more on the forecast than on CGM, but weakly. It is 18% of onsets.

## It is a personal trait

Each person's median level 5 min before onset, for people with at least 10 onsets:

| Level at onset | Weighted median | p10–p90 across people | Split-half Spearman |
|---|---|---|---|
| CGM | 86 | 80–93 | 0.61 |
| Forecast minimum, 15 min | 74 | 67–84 | 0.61 |
| Forecast minimum, 30 min | 65 | 57–81 | 0.60 |
| Forecast minimum, 60 min | 60 | 43–74 | 0.69 |

## For replay's shoulder

- **Drive the defense hazard from where glucose is heading in the next 15–30 min,** for example the forecast minimum over
  15–30 min, or CGM plus trend. Don't use the deep or late part of the forecast.
- **Shape:** the hazard climbs smoothly from about 0.09 per 15 min at 105–110 to about 0.21 at 85–90, 0.25 at 70–75 and
  0.40 at 50–55 on CGM. On the 15-min forecast minimum it is about 0.15 at 85–90 and 0.19 at 70–75.
- **Make it a person trait, not one curve.** Each person has a level at onset, CGM median 86 with p10–p90 80–93, and their
  own hazard scale.
- **Most of the shoulder is an unlogged rise, not entered carbs.** In a counterfactual it should follow the counterfactual's
  15–30-min trajectory.

## Limits

- **72 Loop-app donors, unweighted** except for the level-at-onset row. The twiist half of the cohort has no recorded forecast.
- **An ICE rise is not proof of eating.** Counter-regulation and slower insulin action look the same, as in the earlier
  handoff. Part of an ICE onset is mechanically the fall slowing, which is why the comparison is made on top of current ICE.
- **The 15-min look-ahead and the thresholds are choices:** typical + 60 mg/dL/h, and the episode definition.

**Code and evidence:** `~/.loop-eval/runs/2026-12-10-defense-signal/`.
- `episodes.py` → `steps.parquet`, `episodes.csv`.
- `pull_fc.py` → `fc.parquet` (aliases only; one bounded warehouse scan).
- `hazard.py` → `summary.txt`, `hazard_levels.csv`, `shoulder_hazard.csv`, `discrimination.csv`, `per_person.csv`,
  `split_half.csv`.
