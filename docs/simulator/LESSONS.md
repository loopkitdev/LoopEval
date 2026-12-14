# Lessons — simulator (replay)

Numbered, newest last. Negative results, method traps, bars changed and why.

1. **Carb-ratio edits: the replay already gets the insulin right; the prediction gap is not meal insulin
   (2026-12-14, TIDEPOOL-296).** The replay gives the person's manual boluses verbatim, so a carb-ratio edit
   could not reach meal insulin. That looked like the cause of the scoreboard's carb-ratio miss: ΔTIR about
   2–3 points short in each direction. An opt-in `--candidate-meal-bolus-follows-cr` (branch
   `replay/cr-follow`, not on main) scales each meal bolus by crField/crCandidate on the carbs it covered.
   - **The switch works but changes nothing that matters.** On calibration people's carb-ratio edits (99 people,
     118 edits), manual insulin follows the edit (log slope 0.61 on log CR ratio). The scoreboard statistics
     barely move: ΔTIR bias −0.78 → −0.78, r 0.32 → 0.33, spread ratio 0.45 → 0.49.
   - **The field shows the same insulin response, so the replay with the switch is faithful.** On the same edits,
     netted against matched settings-free days (the placebo reference), the log slopes are: manual 0.63 field vs
     0.61 replay; automatic plus basal −0.06 vs 0.01; total 0.17 vs 0.17. Loop does not take the change back in
     either. Total insulin moves little because manual boluses are under half of it (median share 0.42). On edits that change only the carb ratio, the field's manual insulin moves less than the replay's (0.19 [−0.13, 0.58] vs 0.54), with the intervals overlapping. Handoff: docs/handoffs/2026-12-14-eda-ice-cr-edit-equal-insulin.md.
   - **So the missing glucose change comes at the same insulin.** It is behavior around the edit (what people
     eat, enter and when they bolus) or the body's response, not the dose. Held-out people were not scored: the
     calibration people already miss the registered bar.
   - Evidence: `runs/2026-12-14-cr-field-insulin/` (field_insulin.py, replay_vs_field.csv) and
     `runs/2026-12-14-replay-predboard/` (traces_crf, bar.py).

2. **"Both regression slopes near 1" cannot be met when r is small (2026-12-14, TIDEPOOL-299).** The slope of
   prediction on reference times the slope of reference on prediction is r². A right-sized predictor has
   reference-on-prediction slope 1, and its prediction-on-reference slope is then r². Read a small
   prediction-on-reference slope as weak correlation, not as a body that absorbs change. The criterion is
   reference-on-prediction ≈ 1 first, then the highest r. By it the trigger body is right-sized on the low side
   (0.73 / 0.94 for Δt<70 / Δlows, held-out). The static body overstates low-side change 3–5×. Its
   counter-regulation gain is not the cause: 0.1, 0.2, 0.3 and 0.4 give the same statistics within 0.03.

3. **A refit of a shared input keeps its fitter's window, is announced first, and leaves a trail (2026-12-14).**
   The v37 back-fill refit `low_response_trigger.json` in place across the bed pools. That broke another role's
   bit-reproduction, and in one pool it overwrote another role's private fits. Since then:
   - keep the prior file beside the new one;
   - write a dated `TRIGGER_REFIT_<date>.md` / `.csv` with checksums beside the exports;
   - tell the fitter before refitting;
   - from the next refit on, record `fitAt` / `source` inside the file.
