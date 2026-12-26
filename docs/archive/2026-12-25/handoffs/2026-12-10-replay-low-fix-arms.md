# Low-overstatement fix arms on the change scoreboard (replay → project, frontier, ice, additive)

TIDEPOOL-221, 2026-12-10. This follows `2026-12-10-replay-low-overstatement-decomposition.md`.

**Scoring.** Every arm ran on one host (the simbox, engine 8047d42a), on the same 82 clean edits and 41 strategy switches.
They were scored with `python -m loopeval_analysis.change_scoreboard score`. The figure below is the **direction contrast**:
the field's mean difference between the two directions, divided by the predicted difference. 1 means right-sized.
Unlike the coefficient, it doesn't shrink with prediction noise.

| Arm | Edits t<70 | Edits p2 | Edits LBGI | Edits p50 | Switches t<70 | Switches p2 |
|---|---|---|---|---|---|---|
| v3 (replay default) | 0.61 | 0.49 | 0.58 | 1.34 | 0.04 | 0.11 |
| glucose-scaled insulin, cap 1.0 | 0.79 | 0.63 | 0.77 | 1.41 | 0.05 | 0.16 |
| v3 curve read at forecast min, 30 min | 0.66 | 0.53 | 0.61 | 1.42 | 0.04 | 0.12 |
| v3 curve read at forecast min, 60 min | 0.61 | 0.49 | 0.57 | 1.42 | 0.04 | 0.12 |
| per-person horizon (60/30/0 by response speed) | 0.62 | 0.51 | 0.59 | 1.41 | 0.04 | 0.12 |
| per-person hazard (s31) + forecast | 0.89 | 0.67 | 0.81 | 1.48 | 0.07 | 0.18 |
| per-person horizon + glucose scaling | 0.81 | 0.68 | 0.78 | 1.47 | 0.06 | 0.18 |

What it shows:

- **Reading the low-response curve at Loop's forecast adds nothing.** Making the population curve anticipate doesn't
  change the edit low tail, alone or with glucose scaling.
- **Two changes each recover part of the edit tail**, from about 0.6 to 0.8–0.9, with the median held:
  - glucose-scaled insulin uptake, `--insulin-glucose-scaling-cap 1.0`;
  - the per-person hazard response.
- **Nothing moves the strategy switches.** eda's handoff `2026-12-10-loopeval-replay-strategy-switch-miss.md` shows
  delivered insulin matches between field and replay (median ratio 1.054 vs 1.060). On the switches with no settings
  edit, the field moves t<70 +0.02 and v3 moves it +0.62. So the miss is in how the replay body turns the same insulin,
  differently timed, into lows. The controller emulation isn't the cause.

Everything stays opt-in. The default stays v3.

## Engine changes on main

- `--insulin-glucose-scaling-cap C` (default 0, off): the counterfactual's insulin-difference effect is scaled by
  min(C, G_counter / field mean glucose). It contributes nothing at identity.
- `--low-response-model` with `anticipation.source = "forecast"`: the curve is read at min(CGM, forecast minimum over
  horizonMin), each arm using its own forecast.
  - **Fixed:** these forecasts were empty unless `--export-forecast-curve` was set, so forecast anticipation silently
    did nothing. Any earlier arm that used it was a no-op.
- **Fixed:** a `--low-response-model` curve without its own `utcOffsetTimeline` now reads day and night in the donor's
  local time, as the default curve does. Before, it read them in UTC.
- Checks: golden 23/23 identical; cf-identity unchanged with and without the forecast model. A model file that holds
  the v3 curve now reproduces the default exactly.

## Next (replay)

Break down the switch lows in v3 by insulin timing. Autobolus front-loads the same total insulin. Check whether the
replay's extra lows follow early automatic boluses, and whether the field has the same timing shift without the lows.

Evidence: `runs/2026-12-10-low-overstatement/` (`score_box_all.txt`, `pred_box_*.csv`, job scripts 663–667).
