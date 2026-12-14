# Prediction scoreboard

How well each simulator predicts what really happened when people changed something (GOALS.md, third track). The
events are the natural experiments in the BDDP, scored on the held-out people in `natural-experiment-holdout.csv`.
Each role adds a dated row when its simulator changes; project keeps the table.

**Metrics.** Each person's predicted change (after − before) is compared with their field change.

**Field reference.** Every column compares the prediction with the `ref_` columns of
`natural-experiment-placebo.csv`, not the raw field change. `ref_` is the field change minus the change on matched
settings-free days from other people. Rows posted before 2026-12-14's reference used the raw field change and are
marked raw.

| Column | What it is |
|---|---|
| ΔTIR bias | Mean of (predicted − field) change in TIR, points |
| ΔTIR r | Correlation of predicted with field change in TIR, per person |
| Δt<70 bias, r | The same for time below 70 |
| Lows | Predicted / field change in low episodes (< 70 for ≥ 15 min) per person-week |
| Hourly | RMSE of predicted − field change in mean BG across eight 3-hour bands, mg/dL |
| n | Held-out people, events |

| Date | Simulator | Version | ΔTIR bias | ΔTIR r | Δt<70 bias | Δt<70 r | Lows, pred / field | Hourly RMSE | n | Notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 2026-12-14 | additive | nr5 (e32 arm `pqe1`, pilot arm `sb1`) | −2.57 | +0.31 [+0.05, +0.52] | +0.43 | +0.31 [+0.12, +0.48] | +0.76 / −0.50 | 20.5 (field sd 20.8) | 96, 127 | Edits only. e32: 83 of 84 held out (ΔTIR bias −2.20, r +0.24); pilot: 13 of 25 (−4.96, +0.49), the rest have no twin template or run. Controls are not scored: a twin has no calendar, so its predicted change is 0 by construction. The predicted spread is a third of the field's (hourly sd 7.5 vs 20.8). Field TIR rises 2–5 points after an edit, and the twin predicts ~0. Lows go the wrong way: the twin predicts a rise, the field a fall. `runs/2026-12-14-additive-predboard/` |
| 2026-12-14 (raw) | ice generator | mu (`pssq9lki`, gain 1.25 ramped 90–160, personal mealtimes and meal size by hour), trainings 0–4 | −0.68 | +0.24 [−0.06, +0.50] | +0.31 | +0.41 [+0.17, +0.60] | +0.45 / −0.59 | 24.6 (field sd 25.4) | 80, 101 | Edits only, e32 held-out people. The prediction is made before the edit: the generator runs the pre-edit window with the after-edit settings minus the same window with the before-edit settings, averaged over 3 seeds × 5 trainings. The field change is the 13 days after minus the 13 days before. The clean mask is the field's on both sides. The predicted spread is half the field's (ΔTIR sd 4.1 vs 8.1; hourly sd 9.8 vs 25.4). Field TIR rises 1.0 after an edit, and the generator predicts +0.3. Lows go the wrong way: the generator predicts a rise, the field a fall. Pooled hourly band bias is small (RMSE 3.0 mg/dL over the eight bands; largest +5 to +6 at 18–24 h). Its low excess is in starts within 3 h of a manual bolus (0.75 vs 0.57/day). Box `runs/2026-12-10-ice-behtrend/754*`, ice LESSONS 278. |
| 2026-12-14 | ice generator | mu (`pssq9lki`, gain 1.25 ramped 90–160, personal mealtimes and meal size by hour), trainings 0–4 | −2.05 | +0.48 [+0.26, +0.65] | +0.28 | +0.51 [+0.28, +0.66] | +0.65 / −0.31 | 19.5 (ref sd 20.2) | 81, 120 | eda's final held-out e32 list (126 events, union of the additive and ice screens) scored against `ref_`. Each event is predicted on eda's own day. The prediction is made before the edit: after-edit minus before-edit settings over the pre window, 3 seeds × 5 trainings. 6 events have no prediction because the generator run failed or the window has too little clean data: e205_0615, e231_0822, e276_0623, e311_0813, e478_0809, e478_0908. The ranking is better than on the raw list, but the size of the change is short. Ref ΔTIR is +2.7, and the generator predicts +0.7; the predicted spread is about half the reference's (ΔTIR sd 3.9 vs 7.2, hourly sd 9.3 vs 20.2). Lows: the generator predicts a rise and the reference a small fall, so this is a real error. It traces to bolus timing: the generator boluses before the meal where about 45% of field boluses come after eating begins (ice LESSONS 279). |
| 2026-12-14 | replay | engine 88b90ccd, default body (`--low-response trigger`), ice_e35 / ice_v35 exports (v35 with the v37 no-Loop-dosing rows) | −2.18 | +0.50 [+0.32, +0.66] | −0.03 | +0.31 [+0.14, +0.50] | −0.06 / −0.18 | 20.3 (ref sd 21.5) | 97, 127 | Edits only, against `ref_`. The prediction is made before the edit: the pre window replayed through the standard counterfactual with the after-edit settings, minus the same window with the field's settings; per-donor deployed config (RC, strategy, curves, extra flags). e32: 82 people, ΔTIR r +0.50; pilot: 15, r +0.50. The predicted change tracks the edit's size (r 0.68 with the log basal/ISF insulin change), but its spread is a third of the reference's (ΔTIR sd 2.8 vs 7.9), and it predicts +0.7 where the reference shows +2.9. The low side goes the right way: edits that cut insulin predict t<70 −0.8 (ref −1.1), edits that add it +0.5 (ref +0.4). Basal/ISF edits that cut insulin are right-sized (ΔTIR −1.2, ref −1.1); the missing gain sits in carb-ratio edits (about 2–3 points short in each direction) and edits that add insulin. **First fix:** manual meal boluses follow the edited carb ratio. Replay gives the person's boluses verbatim, so a carb-ratio edit cannot reach meal insulin. Develop it on the calibration people, not these. `runs/2026-12-14-replay-predboard/` |
