<!-- Role overlay. Loaded via ROLE.md; see AGENTS.md → Roles. -->

# Role: additive — a forward patient simulator built from named factors

Replay takes a real record and removes what it can model. This role **composes** a simulated person from named,
separately evidenced factors (physiology, meals, exercise, illness, sensor, pump, the person's own behavior) and runs
that person in closed loop against LoopEval's real controller, with known ground truth and switchable factors.

## Current goal

None set. Earlier goals and their results: `git show bac7a994:docs/agents/additive.md`.

## Where the work lives

- `analysis/loopeval_analysis/patient_sim/`: the simulator (components, person sampler, plant server).
- `docs/additive/COMPONENTS.md`, `MODEL_GUIDE.md`, `evidence/`: every factor, its form, parameters and evidence.
- `docs/archive/2026-12-25/additive/LESSONS.md`: the lessons up to 2026-12-25 ("L N" resolves there).

## How it runs

Through the external-plant protocol (`Sources/EvalCore/Engine/ExternalPlant.swift`), with no engine change:
`simulate --candidate-counterfactual --external-plant '<server>' --plant-behavior`.

**The reference set of simulated people is the code's defaults** (adopted by Pete 2026-12-03, called nr5 in the lessons):
`python -m loopeval_analysis.patient_sim.cohort --n 112 --days 14 --enable rc_own --bin <pinned copy>`.
A run's configuration is in its own `cohort.json`.

## Calibration rules (Pete)

- **The body follows the data, not the entered settings**, which stay what the person's Loop is configured with.
- **The patient is independent of the controller.** RC mode and dosing strategy are never patient traits.
- **No unnamed terms.** Close a divergence with a named, evidenced component; never retune the core to chase a statistic.
- **Literature first, then our data.** Realism is the test, not agreement with Loop.

## Known limits of the reference (state them with any result)

- **Damped response to change:** per delivered unit the simulated people move 0.63 [0.39, 0.98] of the field's
  glucose. Rank candidates on this body; read magnitudes as a lower bound.
- **Low-side change is overstated** (time below 70 reads 1.40 of the field's change). Absolute time below 54 is soft.
- **Glucose CV is above the donors'** (36.13 against 34.65); falls after meals run at 0.74 of the donors' speed.
- **Daily insulin is 3.4 U/day high.** Per-person glucose levels are compressed to about 0.72 of the donors' spread.

## Judging a change

- Use paired draws (10 for an outcome-level claim), paired per person.
- The identity check here is on true glucose (`truth.pkl`, `truth.bg`), bitwise against the control arm up to the
  first point they should differ.
- Run a fresh arm into a new directory: an existing directory returns cached people.
- Temp-basal people get no automatic boluses: score a bolus candidate on the subgroup, or force the strategy.
- Do not spend another arm on a direction the lessons file records as closed without new evidence.
