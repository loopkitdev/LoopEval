# Prediction scoreboard

How well each simulator predicts what really happened when people changed something (GOALS.md, third track). The
events are the natural experiments in the BDDP, scored on the held-out people in `natural-experiment-holdout.csv`.
Each role adds a dated row when its simulator changes; project keeps the table.

**Metrics.** Each person's predicted change (after − before) is compared with their field change.

**Field reference.** The low-side columns (Δt<70, Lows) use the field change net of the matched-placebo
control change. Low measures drift down on control days too (−1.03 lows per person-week on pilot controls,
additive 2026-12-14), and that drift is not the edit's. ΔTIR is raw until the matched placebo exists: random
control dates show no TIR drift (+0.36), but they can't match the selection of editing after a bad stretch.
The matched placebo is control dates whose pre-window TIR and t<70 match the edits'; eda builds it once, for
every simulator to use.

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
| 2026-12-14 | ice generator | mu (`pssq9lki`, gain 1.25 ramped 90–160, personal mealtimes and meal size by hour), trainings 0–4 | −0.68 | +0.24 [−0.06, +0.50] | +0.31 | +0.41 [+0.17, +0.60] | +0.45 / −0.59 | 24.6 (field sd 25.4) | 80, 101 | Edits only, e32 held-out people. The prediction is made before the edit: the generator runs the pre-edit window with the after-edit settings minus the same window with the before-edit settings, averaged over 3 seeds × 5 trainings. The field change is the 13 days after minus the 13 days before. The clean mask is the field's on both sides. The predicted spread is half the field's (ΔTIR sd 4.1 vs 8.1; hourly sd 9.8 vs 25.4). Field TIR rises 1.0 after an edit, and the generator predicts +0.3. Lows go the wrong way: the generator predicts a rise, the field a fall. Pooled hourly band bias is small (RMSE 3.0 mg/dL over the eight bands; largest +5 to +6 at 18–24 h). Its low excess is in starts within 3 h of a manual bolus (0.75 vs 0.57/day). Box `runs/2026-12-10-ice-behtrend/754*`, ice LESSONS 278. |
