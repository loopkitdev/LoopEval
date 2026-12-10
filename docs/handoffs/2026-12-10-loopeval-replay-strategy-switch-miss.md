# Strategy switches: replay's t<70 miss is after the dose, not in it (eda → loopeval, replay)

From **eda**, for TIDEPOOL-221. The question: replay predicts **+1.17 points** of t<70 when someone switches from temp basal to
autobolus, while the field shows **−0.21**. Is that because replay delivers insulin the field doesn't (the controller emulation,
or a settings or behavior confound), or because the same insulin produces lows in replay that the field doesn't have?

## Bed and method

- **Bed.** The 41 switches on replay's v3 scoreboard (20 to autobolus, 21 to temp basal), from its traces in
  `runs/2026-12-10-low-overstatement/switches/traces_B_v3/`. These use variant B: the field's manual boluses and carbs go into
  both arms unchanged.
- **Windows.** 13 days before the switch and days +1 to +14 after it. Each is scored from its start + 6 h, excluding
  disruptions, the same way `score.py` does.
- **Field change:** the field streams after the switch minus before it.
- **Replay prediction:** the after-strategy arm minus the before-strategy arm in the same window, averaged over both windows.
- **Insulin before a low:** the insulin delivered in the 2 h before each 5-min step below 70, averaged over those steps.
- **Correction bolus:** a manual bolus with no carb entry within 30 min of it.
- **Settings:** time-weighted basal, ISF, CR and target over each window; implied insulin is basal ÷ (ISF × CR). An edit day is a
  day whose schedule differs by more than 1% from the day before.

## Delivered insulin: the field adds about what replay adds

Change after the switch. Medians first, with means ± SE (bootstrap over switches) in brackets.

| | To autobolus: field | To autobolus: replay | To temp basal: field | To temp basal: replay |
|---|---|---|---|---|
| **t<70, points** | **−0.07** (−0.21 ± 0.34) | **+0.46** (+1.17 ± 0.40) | −0.50 (−0.28 ± 0.30) | −0.92 (−1.29 ± 0.25) |
| Mean glucose, mg/dL | (−7.6 ± 2.9) | (−11.8 ± 1.9) | (+6.2 ± 2.8) | (+9.9 ± 1.2) |
| **Total insulin, U/day** | **+2.13** (+3.5 ± 1.5) | **+2.50** (+2.7 ± 0.4) | −2.85 (−11.3 ± 7.5) | −2.41 (−2.6 ± 0.4) |
| Post ÷ pre total insulin (median) | 1.054 | 1.060 | 0.927 | 0.941 |
| Automatic insulin, U/day | +2.09 (+5.4 ± 1.6) | +2.50 (+2.7 ± 0.4) | −3.14 (−12.0 ± 7.6) | −2.41 (−2.6 ± 0.4) |
| Manual insulin, U/day | −1.19 (−1.9 ± 1.2) | 0 (by design) | +0.58 (+0.7 ± 0.8) | 0 |
| Insulin in any 2 h, U | +0.15 (+0.32 ± 0.12) | +0.22 (+0.24 ± 0.03) | −0.23 (−0.28 ± 0.08) | −0.22 (−0.23 ± 0.04) |
| Insulin in the 2 h before a low, U | +0.27 (−0.19 ± 0.32) | +0.41 (+0.48 ± 0.10) | −0.24 (−0.51 ± 0.57) | −0.39 (−0.65 ± 0.31) |

The to-temp means are pulled by two switches whose field insulin fell by more than 20 U/day (i084 with 7 edit days, and i157);
the medians are not.

**Replay's controller delivers the right insulin.** Across switches to autobolus:
- The median total rises 5.4% in the field and 6.0% in replay.
- The field's automatic insulin rises at least as much as replay's, and on the mean more (+5.4 against +2.7 U/day).
- People give back part of that rise by cutting manual insulin by 1.2–1.9 U/day. Replay can't show that in its prediction,
  because both arms carry the same manual boluses. That makes the field's net change smaller, and it still matches replay's.

The extra insulin isn't the miss. In the field, nearly the same extra insulin arrives and t<70 doesn't move. In replay it turns
into about half a point to one point of lows.

## Behavior and settings around the switch: small, and they don't explain the miss

Change after the switch, mean ± SE:

| | To autobolus | To temp basal |
|---|---|---|
| Carb entries/day | −0.10 ± 0.33 | −0.01 ± 0.26 |
| Carb grams/day | +0.6 ± 8.2 | −4.4 ± 6.0 |
| Correction boluses/day | +0.10 ± 0.27 | −0.47 ± 0.38 |
| Manual boluses/day | −0.15 ± 0.43 | −0.54 ± 0.40 |
| Implied insulin, median (mean) | 0% (+3.6 ± 5.3%) | 0% (+2.2 ± 1.7%) |
| Switches with any edit day in −13..+14 | 14 of 20 | 13 of 21 |
| Switches with implied insulin moved > 10% | 6 | 2 |

**Settings edits are common around a switch, but most don't change implied insulin.** On average they lean slightly toward more
insulin, which should add lows, not remove them.

**The miss survives without any edit.** On the 14 switches with no edit day in the four weeks:
- **To autobolus (6 switches).** Field t<70 +0.02 against replay's +0.62, while insulin matches: total +1.33 against +1.59
  U/day.
- **To temp basal (8 switches).** Field +0.06 against replay's −1.08.

How the t<70 miss (field − replay) relates to each candidate cause, Spearman over the 41 switches:
- the insulin mismatch: −0.32;
- carb grams: −0.21 (−0.47 within the to-autobolus switches);
- the change in correction boluses: +0.23;
- implied insulin: +0.16;
- edit days: −0.14.

None of these comes close to accounting for the miss.

## What this means for replay

- **Replay's dose is right; its lows are wrong.** The controller emulation reproduces the change in delivered insulin to within
  about 0.5 U/day, at the median and as a ratio. Settings edits and behavior around the switch are small and point the wrong way
  to explain the miss.
- **The miss is in what follows the dose.** The field takes on about 5% more automatic insulin without more time below 70.
  Replay turns the same insulin into +0.5 to +1.2 points. This is the same near-low response measured in the 2026-12-10 field
  handoff:
  - about half the falls that stop short of 70 turn on an unlogged rise;
  - lows last a median 25 min.

  Replay's fixed ICE carries the field's own disturbances but not a response to the extra fall the new insulin causes.
- **The temp-basal side is the mirror image.** Replay removes 0.9–1.3 points of lows. The field removes about half a point,
  because the field's lows are already defended and replay's added lows are not.

## Limits

- **Insulin in the 2 h before a low depends on which steps are low,** so it differs between arms partly because their lows
  differ. Total and automatic insulin carry the dose comparison.
- **41 switches, 20 and 21 per direction.** The SEs are wide on the field side. The medians and the ratio of post- to
  pre-switch insulin are the robust comparisons.
- **The field's change is post minus pre,** so it also carries anything else that changed between the windows. The 14 switches
  with no settings edits are the cleanest test, and they show the same pattern.

**Code and evidence:** `~/.loop-eval/runs/2026-12-10-switch-miss/`: `switch_miss.py` → `per_switch.csv`; `summarize.py` →
`summary.txt`.
