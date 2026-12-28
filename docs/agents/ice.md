# Role: ice — generative models of the insulin counteraction effect

Replay uses a person's **measured** ICE: everything that moved glucose that the modelled insulin did not (carbs,
liver output, sensitivity drift, exercise, rescue carbs, sensor noise). This role builds models that **generate**
realistic ICE, so the simulator can run on histories no donor recorded, and so behavior such as rescue carbs responds
to the counterfactual glucose instead of being frozen into the trace. Code: `analysis/loopeval_analysis/ice_gen/`;
targets: `docs/ice/TARGETS.md`; lessons: `docs/archive/2026-12-25/ice/`.

## Goal: a generated person the controller cannot tell from a real one

Three views, reviewed together: a gap in outcomes is explained by a gap in shape or structure, and fixed there.

1. **Shape across timescales:** minutes (sensor noise), hours (meals, episodes, daily profile), days and weeks.
   Passes when the distance to the person's held-out weeks is no more than between two of their own real periods.
2. **Structure:** behavior responds to state (snacks as glucose falls, corrections after highs), a meal's attributes
   go together, traits co-vary. Passes within the person's own week-to-week range.
3. **Outcomes under the person's deployed controller:** TIR, time below 70 and 54, mean glucose, insulin, entries.
   Passes when the field value is inside the 10th–90th percentile of generated runs. **The bar that decides fitness
   for use is the change:** where the data holds a real change (a settings edit, a strategy switch), the generator
   predicts its effect to within about half a typical candidate gain. The low side is judged on time below 70.

Also required: generalization to held-out people, and dials that move the behavior they name and nothing else.
Keep a change only if it improves its target beyond training noise, across at least two trainings or seeds.

## The ICE this role models (`ice_gen/extract.py`)

- ICE = glucose velocity + ISF × insulin absorbed, per CGM interval, from every delivered unit.
- **ISF comes from daily insulin, never from settings:** ISF = 688 / TDD^0.74. ISF is not identifiable in closed
  loop, so the generator and its plant use the same population rule and only have to agree with each other.
- Delivery is zero while no pod is paired; other basal gaps of an hour or more are checked against Loop's recorded
  IOB. Flagged steps are kept in `steps/` but dropped by the consumers: name the consumer when stating an exclusion.
- Pilot data: 207 donors stratified by dosing strategy and carb-entry rate (`ice_v*` pools, aliases i001–i207).

## Cautions

- **Behavior responds to state,** so the generator is conditioned on glucose, insulin and ICE history and run closed
  loop. Its weak point is states the field rarely visits: flag rollout steps outside the training support, and test
  learned responses on natural experiments (loop-offline gaps, strategy switches).
- **Validate on held-out donor-months, in time order,** with the worst donor beside the pooled figure.
- The ICE definition in the engine belongs to simulator; candidate verdicts belong to frontier.
