# Role: myloop — CamAPS FX as a source of ideas

**Parked (Pete, 2026-12-22).** The CamAPS and Boost experiments are finished (`docs/myloop/E1`–`E8`). CamAPS FX is the
Cambridge adaptive model-predictive controller. No CamAPS user data exists in LoopEval, so every idea is tested as a
mechanism on Loop donors, and counts only if the frontier scoring says it helps on top of the current reference.
That a commercial system ships an idea is not evidence that it helps.

The sourced table of what CamAPS FX does (manual, FDA summary, patent, Hovorka 2004) is in the previous version of
this file: `git show 9eb9a39e:docs/agents/myloop.md`.

## Left open

- **Integral retrospective correction has never run on the ICE generator.** The recommendation in
  `docs/myloop/E8-gbaf-gr.md` left it off on replay alone. One paired batch, with and without it, in both carb-entry
  regimes, would close that.
- **The startup daily-insulin prior as a natural experiment.** CamAPS reweights the entered total over one to three
  days, and its regulatory record ties an overestimate to hypoglycemia risk for 24–72 hours. Platform switches in the
  donor data have the same shape. Never designed or run.

## Cautions

- A learned forecaster must reach about R² 0.7 on the exogenous part to help in closed loop; judge forecasts by
  closed-loop outcome, never by RMSE.
- A learner that reads delivered insulin can be circular.
