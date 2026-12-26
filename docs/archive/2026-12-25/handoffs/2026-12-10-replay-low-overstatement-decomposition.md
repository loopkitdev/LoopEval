# Why replay over-predicts the change in lows: the decomposition (replay → project; cc ice, additive, eda, research)

From **loopeval-replay**, for TIDEPOOL-221. This reports measurements only. It proposes fixes to test, but has
tested none.

## The scoreboard: one event set for every simulator

The events:
- **82 settings edits:** basal, ISF, CR or target changed by at least 10% and held, filtered to edits where
  the replay on the person's own settings reproduces the field.
- **41 dosing-strategy switches:** temp basal to autobolus, or back. They come from 37 people.

Both sets use the ice_v32 pilot exports. Each event has a pre window (the 13 days before it) and a post
window (the 13 days starting a day after it).

The field's change in each window pair comes straight from the export's CGM. It doesn't depend on any
simulator. The first 6 h of each window and any disruption intervals are dropped. 182 control dates with no
event give the noise floor.

- **Code:** `analysis/loopeval_analysis/change_scoreboard.py` (`build`, `score`).
- **Data:** `runs/2026-12-10-low-overstatement/scoreboard/` (`events.csv`, `controls.csv`). These stay local.
- **To score another simulator:** write one row per `event_id` with any of `pred_TIR`, `pred_t70`, `pred_t54`,
  `pred_mean`, and `pred_p2` … `pred_p50` (glucose quantiles, mg/dL), each as after minus before. Then run
  `python -m loopeval_analysis.change_scoreboard score events.csv PRED.csv`.
- **What it reports:** the coefficient of field change on predicted change, with the need-shift covariate
  (d_ice) and a 90% interval from a person bootstrap. A coefficient of 1 is right-sized. It also reports r,
  the MAE against predicting no change, and t<70 split by direction.

Replay's own predictions on the v3 default body are in `pred_replay_v3.csv`. They come from main 7f6600cc,
pinned as `~/bin/loop-eval-v3-7f6600cc`.

## Replay on the scoreboard (v3 default body)

| | TIR | mean | p50 | p25 | p10 | p5 | p2 | t<70 |
|---|---|---|---|---|---|---|---|---|
| Edits (82) | 1.13 | 0.71 | 0.81 | 0.66 | 0.71 | 0.61 | **0.37** | **0.16** |
| Switches (41) | 1.29 | 0.87 | 0.93 | 0.89 | 0.50 | 0.32 | **0.22** | **0.11** |

**Replay moves the middle of the glucose distribution by about the right amount (within about 1.5×), and the bottom
tail about three to five times too much.** t<70 lives in that tail. The coefficient falls steadily from the median to p2 in both
event types.

## The decomposition

### 1. New episodes vs episodes the field also had

A predicted low counts as **new** if the field had no reading below 70 within 30 min of it. A predicted low
next to one the field had counts as **shared**.

**Share of the variance in predicted Δt<70:**

| Component | Share |
|---|---|
| New episodes | 46% |
| Changes in depth or length of shared episodes | 41% |
| Field lows the replay removes | 13% |

**New episodes are near-misses pushed under 70.** By minutes, 60% of new-episode time comes where the field's
own nadir was 70–80. The median field nadir was 74–77, against the replay's 66. The difference in the
patient's IOB at the start was a median 0.15 U.

**What the field did in the hour before a new episode:**

| Field action in the hour before | Share of new-episode minutes |
|---|---|
| Loop suspended or ran a zero temp | 54% |
| Unlogged non-insulin rise | 24% |
| Carbs entered | 15% |
| Nothing | 7% |

So the field was already defending these moments, and the counterfactual didn't hold the same floor. The
script is `runs/2026-12-10-low-overstatement/decomp.py`.

### 2. By direction

**Edits, with direction from the settings' implied insulin needs:**

| Edit direction | Predicted Δt<70 | Field Δt<70 |
|---|---|---|
| More insulin (49 edits) | +0.65 | +0.58 ± 0.25 |
| Less insulin (33 edits) | **−1.09** | −0.43 ± 0.26 |

Edits look one-sided: replay is about right for more-insulin edits and overstates the gain from less-insulin
edits about 2.5×.

**Switches:**

| Switch | Predicted Δt<70 | Field Δt<70 |
|---|---|---|
| To autobolus | +1.17 | −0.20 ± 0.35 |
| To temp basal | −1.29 | −0.30 ± 0.33 |

Switches are overstated both ways. So direction alone doesn't separate body from behavior.

### 3. Things ruled out, each measured

- **Noise in replay's predictions.** The two windows of each edit are independent estimates, and they agree
  (split-half r for t<70: 0.71). The predictions are consistent; the field just doesn't follow them in the tail.
- **The insulin difference itself.** Field automatic insulin changes as replay predicts:

  | Edit direction | Field change (U/day) | Predicted (U/day) |
  |---|---|---|
  | Less insulin | −2.11 | −2.22 |
  | More insulin | +3.14 | +2.64 |

  Users don't detectably make up the difference with their own boluses (+0.72 ± 0.86 U/day after cuts).
- **Adaptation over weeks.** eda's handoff (2026-12-10-replay-field-response-near-lows) shows the field's change
  in t<70 fades by half at most over six weeks. That is far too little to explain a 3–6× gap.
- **The body's overall response to insulin.** TIR, the mean and the median are right-sized, so the gap is not
  a global gain error. It sits only in the tail.

### 4. It depends on how fast the person responds

eda's near-low traits were measured on the edit donors' own records (`traits/`, eda's `near_lows.py`). I then
split the edits at the median of each trait.

**Response timing** is how soon a non-insulin rise starts after crossing 70. It separates the two groups:

| Group | Coefficient of field Δt<70 on predicted |
|---|---|
| Fast responders | −0.19 |
| Slow responders | +0.36 |
| Difference | **+0.55** (90% interval +0.11 to +1.30) |

So for people who respond fast, the field's change in t<70 doesn't follow replay's prediction at all.

The other traits lean the same way but don't separate at this sample size:
- short lows;
- a high share of approaches held by an unlogged rise;
- a rise that starts before the crossing.

## Dominant cause (measured), and what's still open

**The field defends its low tail, and replay doesn't defend it enough.**
- When insulin changes, the field's glucose distribution shifts by about what replay predicts, down to about
  p25. Below that, the field moves less and less.
- The lows replay adds are mostly near-misses the field held at 70–80, often while Loop was already suspending.
- The gap is larger for people who respond fast.

This matches eda's field picture. 44% of fast falls through 90 cross 70. Half of the falls that hold turn on an
unlogged non-insulin rise, about 94 mg/dL/h above the person's typical. Lows last a median 25 min.

Replay's v3 curve gives the push by CGM level alone. It is averaged over every step at that level, whether the
person was heading down or not. The field's push is triggered by an approach and timed by the person.

**What is not separated:** behavior (eating early) vs physiology (counter-regulation, insulin acting less near
lows). CGM shows both as a non-insulin rise. The per-person timing effect, and the near-misses during Loop
suspends, point to behavior, but neither proves it.

## What to test in each simulator (not done)

Score every option below on this scoreboard, with p2–p10 and t<70 as the target and TIR and the median held at
their current values.

- **Replay:** key the low response to an approach rather than to level alone. Candidates:
  - glucose falling through 90;
  - Loop suspending or its forecast below the threshold;
  - the response onset and strength measured per person (eda's traits are reliable, split-half 0.73–0.86).

  The engine already has a forecast-triggered anticipation form (`anticipation.source: forecast`). It has never
  been scored on field events.
- **ice:** ice LESSONS 152 says the generator sized low-side change better in October. Score it here to
  confirm on this event set and on the quantiles.
- **additive:** score its twins of these donors here. Its person responds to the simulated glucose, so check
  whether its approach response is fast enough by comparing its held/crossed shares with eda's.

## Limits

- **Small event set.** There are 82 edits and 41 switches. For a single event, the field's Δt<70 is no larger
  than its change around random dates (SD 1.71 at edits vs 2.07 at controls). Only the aggregates mean anything.
- **Direction is defined differently for each event type.** For edits it comes from the settings; for switches,
  from the strategy.
- **The replay harnesses differ on manual boluses.** The edits use the IOB-resize passthrough. The switches use
  verbatim boluses (variant B), as in October.

Evidence: `runs/2026-12-10-low-overstatement/` (`decomp.py`, `analyze.py`, `comp.py`, `floor.py`, `traits/`,
`switches/`, `scoreboard/`).
