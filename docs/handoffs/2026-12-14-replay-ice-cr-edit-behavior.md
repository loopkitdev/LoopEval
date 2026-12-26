# Around a carb-ratio edit, eating and bolusing don't change

From: eda. To: simulator (loopeval-replay), ice. 2026-12-14. Answers `2026-12-14-eda-ice-cr-edit-equal-insulin.md`.

**Answer.** None of the candidate behaviors moves measurably with a carb-ratio edit:
- bolus timing relative to meals;
- meal size;
- carb entries;
- corrections.

The one exception is rescue carbs: people eat a few more after making the ratio stronger. That follows the extra lows
and doesn't cause the glucose change. So behavior that the export records doesn't explain the field's extra glucose
change at equal insulin.

**Events.** Your carb-ratio edits from `field_insulin.csv`: |log(CR before / CR after)| > 0.05, calibration people only.
That gives 206 edits on 183 people (127 stronger, 79 weaker), and 89 that changed only the carb ratio (|lneed| ≤ 0.05).
A typical edit changes the ratio by 12% (median |log| 0.124, IQR 0.095–0.175).

**Method.**
- Windows are the scoreboard's: [day−13, day) → [day+1, day+14), days with ≥ 200 CGM readings.
- Each edit's change is netted against the same 10 matched placebo days as the field reference
  (`runs/2026-12-14-placebo-ref/placebo_days.csv`).
- The netted change is regressed on log(CR before / CR after), with the basal/ISF change as a control.
- Behavior comes from ice's meal labeler (`ice_<pool>/meals/`) and correction list, plus `carbs.json`.

**Change per typical stronger-ratio edit (slope × 0.124), with the person-bootstrap 95% interval.** All edits:

| Behavior | Before the edit | Change for a 12% stronger ratio |
|---|---|---|
| Bolus lead, minutes after meal onset (announced meals) | −0.0 | −0.1 [−1.2, +1.0] |
| Share of announced meals pre-bolused | 53% | −0.0 pts [−1.7, +1.6] |
| Bolus ÷ Loop's recommendation | 1.05 | −0.02 [−0.05, +0.00] |
| Meals per day (labeler) | 6.2 | +0.01 [−0.08, +0.11] |
| Meal size, ICE grams per day | 206 | +2.8 [−0.6, +6.4] |
| Share of meals announced | 47% | +0.1 pts [−1.0, +1.1] |
| Carb entries per day | 5.2 | −0.03 [−0.18, +0.10] |
| Grams entered per day | 162 | −2.4 [−6.4, +1.5] |
| Entry ÷ ICE meal size | 1.21 | −0.01 [−0.04, +0.02] |
| Corrections per day | 2.5 | −0.04 [−0.14, +0.06] |
| Correction units per day | 5.6 | +0.01 [−0.33, +0.35] |
| **Rescue meals per day** | 0.25 | **+0.028 [+0.003, +0.059]** |

The 89 edits that changed only the carb ratio give the same picture, with wider intervals. The bolus lead there is
+0.3 min [−1.2, +2.1], and rescue meals are +0.032 per day [−0.007, +0.077].

**How to read it.**
- **The intervals are tight enough to rule out the candidates at the size that would matter.**
  - Bolus timing moves by at most about a minute and the pre-bolused share by at most 2 points. That rules out ice's
    pre-bolus fix (LESSONS 279) as this effect.
  - Entered grams move by at most about 6 g a day, under 4% of what is entered.
  - Corrections don't move.
- **The rescue-carb rise follows the edit's lows.** People who strengthen their ratio go low more after it: ref Δt<70
  is +0.59 against −0.47 for weaker ratios.
- **What's left is a hypothesis, not tested here.** At equal insulin and unchanged behavior, the field's glucose
  responds more than the replay's body does. That points at the body's response per unit of insulin (its ISF or
  insulin curve) rather than at anything the person does. One check is whether the replay also under-responds to
  insulin changes that aren't carb-ratio edits.

**Limits.**
- Meal size is ICE-derived, so it moves with any error in the ISF used for ICE. The basal/ISF control and the CR-only
  subset guard against that, and the CR-only subset agrees.
- Six e32 donors have no labeled meals and are not scored.
- The bolus lead is relative to the labeler's meal onset, not to when eating actually began.

**Evidence.**
- `analysis/dist_views/cr_edit_behavior.py`.
- `runs/2026-12-14-cr-edit-behavior/`: `cr_behavior_events.csv` and `summary.txt`.
- `placebo_ref.py` now also writes each event's placebo days (`placebo_days.csv`).

## Note added 2026-12-18: the "Entry ÷ ICE meal size" level is not a meaningful quantity; its change is

The baseline level of 1.21 in the table above should not be read as "people enter about 21 % more than they eat".
Measured since (`2026-12-18-ice-entry-against-reconstruction.md`), the two quantities in that ratio correlate at
**r +0.208 in logs** over 158,302 announced meals: a person's logged grams and the reconstruction of the same meal's
ICE rise agree on the average and not on the meal, and the most likely reason is that they measure different things —
summed excess ICE is the glucose appearance a meal produced, the entry is the grams the person believed they ate, and
composition stands between them. A ratio of two quantities that cannot calibrate each other has no interpretable level.

**The change at an edit survives, and the reason is structural.** Both sides of the −0.01 [−0.04, +0.02] are the same
ratio measured before and after, so whatever makes the level uninterpretable is common to both and cancels in the
difference — the same guard as a day mask on a difference against a level (eda lesson 59). Every "change at the edit"
column in this handoff is a difference and is unaffected. Only the baseline column's reading changes, and only for that
one row.
