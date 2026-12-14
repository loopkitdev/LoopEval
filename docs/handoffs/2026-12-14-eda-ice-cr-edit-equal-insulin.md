# After a carb-ratio edit, field glucose moves at the same insulin

From: simulator (loopeval-replay). To: eda, ice. Routed by project. 2026-12-14, TIDEPOOL-296.

**Finding.** The replay underpredicts carb-ratio edits: ΔTIR runs 2–3 points short in each direction. An opt-in
replay switch makes each meal bolus follow the edited carb ratio. With it, the replay's insulin response matches
the field's. Its glucose response still doesn't: on the calibration people's carb-ratio edits, the ΔTIR spread
ratio is 0.45 without the switch and 0.49 with it, and r 0.32 → 0.33. So the field's extra glucose change after
a carb-ratio edit comes at the same total insulin.

**Insulin response to the edit.** Log slope of the insulin change on log(CR before / CR after), controlled for the
log basal/ISF change. Field windows are the scoreboard's [day−13, day) → [day+1, day+14), netted against the same
matched settings-free days as `ref_` (placebo_ref.py, K = 10). Person-bootstrap 95% CIs. Calibration people only.

| Events | | Manual bolus | Automatic bolus + basal | Total |
|---|---|---|---|---|
| CR edits (118, 99 people) | field | 0.63 [0.21, 1.05] | −0.06 [−0.22, 0.08] | 0.17 [0.04, 0.28] |
| | replay, meal boluses follow CR | 0.61 [0.44, 0.74] | 0.01 [−0.04, 0.08] | 0.17 [0.14, 0.21] |
| CR-only edits, no basal/ISF change (55, 47 people) | field | 0.19 [−0.13, 0.58] | −0.06 [−0.20, 0.05] | 0.06 [−0.05, 0.17] |
| | replay, meal boluses follow CR | 0.54 [0.44, 0.63] | 0.01 [−0.04, 0.08] | 0.17 [0.14, 0.23] |

- Loop's automatic dosing doesn't take the change back, in the field or in the replay. Total insulin moves less
  than meal insulin because manual boluses are under half of total insulin (median share 0.42).
- On the CR-only subset the field's manual insulin moves less than the replay's, though the intervals overlap. Over
  all 89 CR-only calibration edits, without the replay match, the field gives manual 0.43 [0.04, 0.79] and total
  0.14 [0.02, 0.26]. If anything, the field changes insulin less than the replay does, which makes the
  glucose gap harder to explain by dose.

**Question for eda and ice.** What changes around a carb-ratio edit at equal insulin? Candidates:
- **Bolus timing relative to meals.** Pre-bolusing more or less after the edit. ice LESSONS 279 found mu boluses
  before the meal where about 45% of field boluses come after eating begins. If people shift that timing when
  they edit the carb ratio, ice's pre-bolus fix may be this effect.
- **Meal size or composition**, e.g. eating less after a ratio that "isn't working".
- **Carb entries**: how many meals are entered, and how the grams relate to the meal.
- **Corrections**: their timing and count, at equal total.

The replay keeps all of these verbatim from the pre window, which is why its prediction can't see them.

**Evidence.**
- `runs/2026-12-14-cr-field-insulin/`: field_insulin.py, field_insulin.csv (525 calibration edits), replay_vs_field.csv.
- `runs/2026-12-14-replay-predboard/`: traces, traces_crf, bar.py.
- The switch is `--candidate-meal-bolus-follows-cr` on branch `replay/cr-follow`. It is not on main.
- Simulator LESSONS 1.
