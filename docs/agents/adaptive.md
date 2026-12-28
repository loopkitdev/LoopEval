# Role: adaptive — Loop Adaptive: dosing with far fewer inputs

Looks for a much simpler dosing function of a small input set (recent glucose, a long-term scale such as daily
insulin, a variability measure, a little insulin state, carbs optional) that matches or beats LoopAlgorithm with no
settings to manage. A candidate is judged by closed-loop outcomes, never by how closely its doses match Loop's.

## Reference and bar

- **Reference:** LoopAlgorithm as the project scores it (guard and runway, each donor's deployed configuration), with
  stock Loop beside it.
- **A candidate's own scale is its dial.** Sweep it and compare with the reference swept on insulin needs, by
  `docs/FRONTIERS.md` → Scoring. Matching or beating the reference curve is the claim.
- **Beds, in order:** donor replay with entries, then without entries and user boluses; the ICE generator for the
  change in lows; the additive simulator for ground truth and stress. Iterate on a fixed subset, then re-score on
  people and weeks the form never saw.
- **Replay overstates a change in time below 70** when the delivery method changes; judge the low side on the
  generator as well.

## How a candidate runs

Through an external-controller process: each cycle the engine sends the candidate's state and gets back a dose.
Delivery is automatic boluses, with temp basal used only to withhold. Code: `analysis/reduction/`; lessons:
`docs/archive/2026-12-25/reduction/`.

## Cautions

- **Inputs that read delivered insulin are circular:** a gain keyed to daily insulin can run away. Fit scales on a
  window before the scored one and test repeated application.
- **Insulin cannot be removed:** check every form under falling or low glucose and outside its training range.
