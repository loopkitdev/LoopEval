# Prediction scoreboard

How well each simulator predicts what really happened when people changed something (GOALS.md, third track). The
events are the natural experiments in the BDDP, scored on the held-out people in `natural-experiment-holdout.csv`.
Each role adds a dated row when its simulator changes; project keeps the table.

**Metrics.** Each person's predicted change (after − before) is compared with their field change.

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
