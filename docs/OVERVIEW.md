# LoopEval in one read

A newcomer's map of the project: what question it answers, the three ways it simulates a person, how we check
those simulations against what really happened, and how a candidate algorithm change earns a verdict. Each section
ends with where the detail lives.

## The question

**What would this dosing change have done to these people?** The change can be to the algorithm, such as a new
retrospective-correction rule, or to the settings, such as a lower ISF in the evenings. The aim is a number, with
uncertainty, before anyone runs the change on their body.

The score always has two sides: **time in range (70–180 mg/dL) up, and time below 70 mg/dL down.** A change that buys
one by spending the other hasn't improved anything. Time below 54 is reported beside every result as a guard: an
unusually large rise in it disqualifies a change, but it is too rare to rank changes on. It has only moved along the aggressiveness trade-off, which any
user can already do by turning their insulin up or down.

## The pieces

```mermaid
flowchart LR
    D["Donor data<br/>Tidepool exports · Nightscout"] --> S["loop-eval simulate<br/>(Swift engine)"]
    C["Candidate<br/>algorithm or settings"] --> S
    S -->|"doses"| B{"Body"}
    B -->|"glucose"| S
    B --- B1["1 · Measured-ICE replay<br/>(in the engine)"]
    B --- B2["2 · ICE generator<br/>(external plant)"]
    B --- B3["3 · Additive simulator<br/>(external plant)"]
    S --> T["Trace"] --> P["Python analysis<br/>scoring · frontier · cohorts"]
```

- **The controller is always the real one.** `simulate` runs the actual dosing code: Loop's `LoopAlgorithm`, or oref
  through `OpenAPSSwift` (the algorithm Trio runs), both as git submodules. It runs every 5-minute cycle: build the
  inputs, forecast, dose, deliver through a pump model, and move on. Emulation flags reproduce the deployed app where it
  differs from the package (`docs/loop-algo-classes.md`).
- **Data.** Donor exports from Tidepool, built by the ETL in `analysis/loopeval_analysis/tidepool/`, and Nightscout
  sites fetched live. Each donor is known only by an alias; real identities, URLs and tokens stay out of the repo
  (`AGENTS.md` → Privacy). The working pool is the **pilot**: a little over 200 Tidepool donors stratified by dosing
  strategy and carb-entry habit, exported at the current ETL version. A handful of older long exports (`bddpNN`) and
  Nightscout users carry the earlier, longer-window work.
- **Output.** Each run writes a JSON trace with both arms step by step: glucose, forecast, recommendation, what was
  delivered, and IOB/COB. The Python package `analysis/loopeval_analysis/` scores traces and draws the plots.

## Three ways to simulate the body

The controller and its inputs are the same in all three. What differs is what supplies glucose after the candidate
doses.

### 1. Measured-ICE replay: replay the person

ICE (insulin counteraction effect) is everything that moved glucose that the modeled insulin did not: carbs, endogenous
production, exercise, illness, sensor artefacts, rescue carbs. Static replay measures ICE once, from the real record,
and replays it under the candidate's doses:

```
counterfactual BG[t+5] = counterfactual BG[t] + observed ICE[t] + insulin effect(candidate doses)
```

The only physiology written down is insulin action. Everything else is the person's real month, at its real times and
sizes. With the field's own doses the counterfactual reproduces the record exactly. That identity is the regression
test the engine is anchored on. Because both arms share the same day, day-to-day variation cancels from the
difference, so paired effects are measured several times more tightly than the levels.

- **Strength:** no fitted cohort and no scenario generator. The messy real world is included for free.
- **Limit:** measured ICE is frozen, so the person's reactions stay where they were in the record even when the
  candidate changes what they would have reacted to. Their **low treatments** are the exception: since 2026-12-11 the
  body treats its own lows (`--low-response trigger`), at the person's own trigger level and size, so a candidate that
  reaches a low the field never had gets a treatment and one that shares the field's approach gets no extra. Meals,
  exercise and illness are still fixed where they were.
- **Run it:** `simulate --candidate-counterfactual`, with no plant. This is the mode documented in depth in the
  [simulator guide](simulator-guide/).

`simulate --decision-time-replay` (DTR) is a non-simulating sibling. Both arms see the identical real history at every
cycle and only recommend. It is the instrument for checking that our controller reproduces the field's decisions, not
an outcome tool.

### 2. ICE generator: learn the person

A neural generative model trained on the donor pool that produces ICE instead of replaying it. It is conditioned on
recent glucose, insulin, ICE and clock time, plus a learned per-person profile. Its behavior heads generate the
person's own carb entries, manual boluses and low treatments **in response to the simulated state**. In effect it
models the person as a second controller.

- **Strength:** all of the person's behavior follows the counterfactual — carb entries and meal boluses as well as
  low treatments, where replay moves only the treatments.
- **Limit:** a learned model interpolates. Where a candidate drives a person into states the data rarely visited, the
  model is extrapolating. A new person must be **enrolled**, with their profile fitted onto a frozen checkpoint and
  checked against held-out days, before the model can stand in for them. How well a change is predicted tracks how
  well the person's own level was enrolled.
- **Known defect:** the generated person eats back most of a carb-ratio change. Its low defense reads the insulin
  of a meal bolus as a low on the way and ignores the carbs. A carbs-aware retrain is the fix in progress.
- **Direction:** named physiology goes in one component at a time, glucose effectiveness first, then
  counter-regulation. Each comes out of the training target, so the network then learns the **residual**: ICE minus
  the modeled components (`docs/archive/2026-12-25/handoffs/2026-10-24-ice-mechanistic-components.md` and the reply beside it).
- **Run it:** `simulate --candidate-counterfactual --external-plant '<plant_v3 command>' --plant-behavior`. The code
  is in `analysis/loopeval_analysis/ice_gen/` (the plant is `plant_v3.py`), and the lessons are in
  `docs/archive/2026-12-25/ice/LESSONS.md`. Owner: the **ice** role (`docs/agents/ice.md`).

### 3. Additive simulator: compose the person

A forward patient model built from named, separately evidenced components: insulin action, glucose effectiveness,
counter-regulation, meals and their absorption, exercise, illness, the menstrual cycle, sensor models per CGM, pump
behavior, and behavior traits such as how a person eats, enters carbs, boluses and treats lows. A virtual person is a
draw of those traits, usually as a **twin** of a real donor's settings and habits.

- **Strength:** it can run situations no donor recorded, such as a person who stops entering meals or switches from
  temp basal to automatic bolus. Every factor can be switched off for an ablation. The true glucose, carbs and
  sensitivity are known, with no inherited rescue carbs.
- **Limit:** it is only as right as its components. Its match against the donors is scored on about 50 statistics
  (`docs/additive/MODEL_GUIDE.md` § 10). Its documented gaps are lows that run short, responses to settings changes
  that are damped, and tight-control twins that aren't tight. Individual twins' effects don't reproduce between
  draws, so its results are read as **category means** (by strategy, entry habit or control level), not per person.
- **Run it:** the same `--external-plant … --plant-behavior` route, from a synthetic data directory the simulator
  writes. The code is in `analysis/loopeval_analysis/patient_sim/`. Owner: the **additive** role
  (`docs/agents/additive.md`).

### How the plants plug in

Plants 2 and 3 speak the external-plant protocol (`Sources/EvalCore/Engine/ExternalPlant.swift`). Each cycle the engine
sends the doses it just delivered and the sample times it needs. The plant returns CGM values and, with
`--plant-behavior`, the person's carb entries, manual boluses and overrides. Everything upstream (the decision, the pump
model, decision timing, bolus sizing) is the unchanged engine. Two runs that differ only in the plant therefore differ
only in the body.

### Which to use

| | Measured-ICE replay | ICE generator | Additive simulator |
|---|---|---|---|
| Physiology beyond insulin | measured, frozen | learned (plus named components as they land) | named components, evidenced |
| Person's reactions | inherited from the record | generated from the simulated state | generated from traits |
| People | the real donors | enrolled donors | twins and synthetic people |
| Ranks ΔTIR and Δmean | best, r +0.50 | close behind, r +0.48 | weaker, r +0.35–0.37 |
| Ranks Δt<70 | r +0.31 | best, r +0.51 | weaker, r +0.23–0.29 |
| Size of a low-range change | **right-sized** with the default body, slope 0.73 / 0.94; 0.18 / 0.27 with the previous one | not reported in this form | 0.61 / 0.74, improving to 0.76 / 0.79 with each twin's own defense |
| Size of a TIR change, same slope | **+1.32** [+0.85, +1.76] — contains 1, so the scaling is not the defect | missing (file on the compute host) | +1.00 [+0.41, +1.49], pending its run-to-run spread |
| Intercept of that fit | **+1.88** [+0.65, +3.11] points at every edit, predicted by nothing | — | +2.68 [+1.46, +3.91] |
| Δt<54 | no tool beats predicting no change | same | same |
| Situations nobody recorded | no | partly | yes |
| Cost | cheap, deterministic | GPU training, seeds, two checkpoints | CPU, seeds, many draws |

The rows on ranking and size come from the natural experiments below.

## Fidelity before frontier

No simulated outcome counts until the replay reproduces the real system. The checks build on each other
(`docs/agents/verification.md`):

1. **Deployment-faithful configuration.** For each donor: insulin model, retrospective-correction mode, the deployed
   app's emulation flags, overrides, edited carbs, and any hidden toggles. A donor export carries its required flags
   in `replay_config.json`, and `simulate` warns when a run departs from them.
2. **Forecasts match the field.** Under DTR, every recorded forecast is matched within a few mg/dL, ranked by the
   worst case, not the average. Only after that does the dose check mean anything: ≤ 0.05 U or U/hr.
3. **Identity.** Identical candidate and baseline give zero dose difference at every step, and the counterfactual
   equals the record.
4. **Golden suite.** `scripts/golden.py check` runs one short case per simulation mode and compares every trace field
   against recorded references after any engine change. Plant cases replay a recorded plant transcript, so the doses
   sent to a plant are checked too.

Each mismatch is a bug to find, not noise to average away. Most of the project's history of wrong answers came from
inputs: stale exports, dropped suspends, mis-flagged boluses, wrong RC mode. Physics was rarely the cause.

## Natural experiments: checking the simulators against real changes

Fidelity shows that the replay reproduces a person's month **as it happened**. It doesn't show that the replay
predicts what happens **when dosing changes**, and that second claim is what every candidate verdict rests on. The
donor record contains real changes made by real people, so we test against those:

- **Settings edits.** Basal, ISF, CR or target changed by at least 10% and held for two weeks or more.
- **Dosing-strategy switches.** Temp basal to automatic bolus, or back.
- **Retrospective-correction mode switches.** Too rare to test so far.

**Design.** Take 14 days before and after each event. In each window, simulate the person on both the old and the new
settings: their own, then the other window's settings applied to the controller only. The predicted change is new
minus old; the scoreboard scores it from the **pre-edit window alone**, the honest "before trying it" case. Four
guards make the comparison fair:

- A **faithful filter**: the run on the person's own settings must reproduce their field within a set tolerance.
- A **placebo-controlled field reference**: the field change *minus* the mean change over 10 matched settings-free
  days from other people, matched on pre-window TIR, pre-window t<70 and the last 4 days' TIR
  (`docs/credibility/natural-experiment-placebo.md`). Every current scoreboard column scores against this, not the raw
  field change.
- A **drawn holdout**: 30% of people by stratum, fixed seed. No role chooses a setting, gain, tolerance or tool from a
  held-out person's outcome (`docs/credibility/README.md`, which also sets out the three different things the phrase
  "held out" covers, only one of which is a leakage control).
- A **noise floor**: the same scoring around random dates with no event.

### What each measure can and cannot show

This is the part that has to be read before quoting any number, and the part the project has twice got wrong. Write
the field change as

> reference change = the dosing effect + every other real-world change over the two windows + the sampling error of
> the 10-day control mean

while a simulator's prediction contains **the first term only** — it changes the controller and nothing else, by
construction. Which statistics survive that follows directly:

| Measure | What it answers | Robust to the extra terms? |
|---|---|---|
| **Correlation** of predicted with reference change, per person | Ranking: does the tool put people in the right order? | Yes in expectation, but **depressed** by them — the ceiling here is low, and ~0.5 is near it |
| **Mean** predicted against mean reference | Bias: is the average effect the right size? | **Yes.** Independent noise does not move a mean |
| **Slope** of the reference regressed on the prediction, 1 = right-sized | Scaling: is a predicted 3 points followed by 3 points? | **Yes.** Noise in the dependent variable widens residuals and lowers r without biasing the slope |
| **Intercept** of that same fit | What appears at every event regardless of the prediction | **Yes**, and it is where a blind spot or a non-dosing gain shows up |
| **Ratio of spreads**, predicted SD against reference SD | *Nothing.* | **No.** The reference's SD contains terms the prediction's cannot, so a correctly sized tool **must** show the smaller spread. Never quote it as evidence of mis-sizing |

Three rules follow, and all three come from a real failure here:

1. **Fit the slope in the right direction.** Reference on prediction. The reverse, prediction on reference, returns
   about r² for a perfectly sized tool — replay's 0.20 and 0.28 on the low side look like severe attenuation and are
   nothing of the kind.
2. **State the predictor's own run-to-run spread beside its slope.** Noise in the *predictor* does attenuate the
   slope, biasing it toward "understates". Replay is deterministic; the generator averages 3 seeds × 5 trainings and
   the twins vary run to run, so without their own spread those two flatter themselves.
3. **Read the intercept, and do not assume it is someone else's problem.** An intervention the model is
   **structurally blind to** has its true effect land in the intercept rather than the slope — replay cannot see a
   carb-ratio edit at all, because it gives the person's manual boluses verbatim. So a constant gain unrelated to the
   *prediction* is not thereby unrelated to the *edit*. Separating "the model cannot see this edit" from "this gain
   was never the edit's" needs the fit run separately on the arms the model can and cannot see.

**How to read the numbers.** Field changes at these events are mostly need and noise: on the largest pool, TIR changes
at real edits are barely more spread out than at random dates. No tool predicts a single edit much better than "no
change". The comparison is about ranking and size across many events. Change in time below 54 is too rare to measure
at single edits: no tool predicts it better than "no change", which is why time below 70 is the low-side axis. And
**every low-range figure names the body that produced it** — changing only the low-glucose response model, on
identical events, moves the size of a low-side prediction three- to fivefold while barely moving its ranking.

**Current position.**

Every figure here is from `docs/credibility/prediction-scoreboard.md`, on held-out people, against the placebo
reference, predicted from the pre-edit window.

- **Measured-ICE replay** ranks ΔTIR best, r +0.50, consistently across pools. **With the default (trigger) body its
  low side is right-sized**, slope 0.73 on Δt<70 and 0.94 on Δlows; the previous static body gave 0.18 and 0.27 on the
  identical events, so the low-range magnitude is a property of the body, not the engine. Its TIR mean is short, +0.7
  against +2.9, and the deficit is localized: basal and ISF edits that cut insulin are right-sized, while **carb-ratio
  edits are structurally invisible** to it and edits that add insulin fall short.
- **The ICE generator** ranks Δt<70 best, r +0.51, and ΔTIR close behind at +0.48. Its low side has the right
  direction problem rather than the right size: it predicts a rise in lows where the reference shows a small fall,
  traced to bolus timing — it boluses before the meal where about 45% of field boluses come after eating begins. It
  also adds lows 1–4 hours after meals, the excess sitting in where meals start rather than in catching falls.
- **The additive simulator** ranks weakest, ΔTIR r +0.35 and Δt<70 r +0.23, improving to +0.37 / +0.29 when each twin
  takes its own donor's low-defense threshold. Its low side overstates by about a third (slope 0.61 / 0.74, or
  0.76 / 0.79 with that threshold), down from about twofold before an engine fix. Its standing limit is the TIR side:
  the twins predict about 0 where the reference shows +2.9. It also gets the field's control-level pattern wrong — in
  the field, people already in tight control gain no TIR and more lows from extra insulin, while everyone else gains
  TIR at no cost in lows (`docs/archive/2026-12-25/handoffs/2026-10-24-additive-response-by-control-level.md`).

The practical rule is to **rank candidates on ΔTIR and Δt<70 from replay and the generator**, treat the size of a TIR
gain as **a floor from every tool**, and **name the body beside any low-range number**. Where the two tools disagree
on the direction of a t<70 change, there is no verdict. Δt<54 is a guard, not a ranking: no tool predicts it better
than no change. Strategy switches remain a gap, and so does a controller switch — tested against a correlation floor
registered before the run and failing it (`docs/credibility/replay-validation-report.md` §6.7).

**The rule used to end "and read the size of a change from the generator". It was withdrawn on 2026-12-17**, together
with the comparison it rested on: the three tools were ranked for size on the ratio of each one's predicted spread to
the field's, which is the measure the table above says answers nothing. Against the current reference no tool has a
measured TIR scaling, and on the low range the ordering has reversed. Worth knowing as a process failure as much as a
measurement one: **the slope was named as the measure in this section the whole time**, and the results documents
drifted onto a ratio of predicted change spread to reference change spread anyway. (Spelled out because at least
three distinct quantities here have been called a "spread ratio" — see the scoreboard's note; only this one is
withdrawn.) A method written once in the map does not survive by itself; it survives by the
documents that quote it saying which measure they used.

Evidence: `docs/credibility/` in full, `docs/archive/2026-12-25/handoffs/2026-10-26-frontier-low-side-t70.md`, ledger entries M11 and
E56, and `docs/archive/2026-12-25/ice/LESSONS.md` 143–148.

## How a candidate earns a verdict

The **frontier** role owns this. The method is in [FRONTIERS.md → Scoring](FRONTIERS.md), and the record of every
candidate tried, failed ones included, is the [candidate ledger](candidates/README.md).

1. **Write it down first.** Add a ledger entry with status `planned` before running. Where a run could tempt a story
   after the fact, register the prediction and the bar it must clear before the numbers land.
2. **Express it in the forecast.** Loop is a feedback controller. Cutting its output gets compensated on the next
   cycle, because the forecast still says high. Changing what it believes (ISF, an offset, a model term) is what lasts.
3. **Beat the dial, not the stock point.** Every candidate is compared against the stock algorithm swept along the
   **insulin-needs dial** (`--candidate-insulin-needs f`: basal ×f, ISF ÷f, CR ÷f), which is what any user can already
   do with an override. A change matters only if it reaches a point that is better on both axes than some setting on
   that curve, near the person's real operating point. That is **lift**, or per-setting dominance. Movement along the
   curve is a trade, not an improvement.
4. **Run it on the cohort, paired.** The standard harness replays the pilot donors deployment-faithfully: 28 days each,
   manual boluses as given, the candidate against the baseline on the same windows. It reports the cohort effect with
   person-bootstrap CIs, the worst donors, and the split by **typical glucose** (tight, middle, high). Who gains often
   differs by control level. A multi-donor result is the only headline; a single-donor or single-window win is a
   hypothesis.
5. **Cross-check across tools.** Rank ΔTIR and Δt<70 on replay and the generator, and give no verdict where they
   disagree on the direction of t<70. **Treat the size of a TIR gain as a floor from every tool** — the measured
   reference-on-prediction slope is +1.32 [+0.85, +1.76] for replay, an interval containing 1, beside an intercept
   of about two points that no tool predicts, so the shortfall is not a scaling any tool can be preferred on.
   Name the body beside any low-range number. Use the additive simulator for situations no donor recorded, such as
   reduced carb entry or a strategy switch, and for ablations, reading its numbers as category means.
   *(Until 2026-12-17 this step read "take the size of the change from the generator"; see Natural experiments
   above for why that was withdrawn.)*
6. **Robustness.** Run the full date range, the operating band, both directions of the dial, the alternative
   manual-bolus handling, and ±10% patient sensitivity. Check IOB at the moment of crossing 54 alongside the t<54 guard.

Candidates that pass go to the upstream algorithm as opt-in experiments. Guard + runway is in the LoopAlgorithm
experiments PR and landing in Loop's development branch. It is a volatility-aware lower forecast band, a post-low cut
to retrospective correction, and a correction reserve sized to what Loop could still take back. Its constants are
frozen while it lands. **A candidate is built on and scored against gr2**, its second version — the flag list is in
[SIMULATORS.md](SIMULATORS.md) — and counts only if it gains over the insulin-needs dial applied to gr2, not over
the stock algorithm.

## Known confounds to keep in mind

- **Rescue carbs** are inherited in replay. This biases against candidates that prevent lows and inflates replay's
  lows deltas.
- **Compression lows** and the CGM's 40 mg/dL floor inflate absolute t<54 in every arm. Deltas hold; absolute values
  are overstated.
- **Insulin delivery is one-sided.** A controller can withhold insulin but never remove it. At the moment of most lows,
  delivery is already zero.
- **Meal announcement** outweighs any algorithm change measured so far.
- **Recommendation is not delivery.** Dose plots must say which stream they show.

## Who works on what

The repo is worked by several agent roles, each in its own worktree with an overlay in `docs/agents/`:

| Role | Job |
|---|---|
| simulator | Engine, CLI, analysis package, fidelity |
| frontier | Candidate verdicts and the ledger |
| ice | The ICE generator |
| additive | The additive simulator |
| eda | Observational study of the donor data |
| trio | oref and Trio fidelity, and Loop vs oref |
| research | Literature, and synthetic oracle worlds where the true answer is known |

Shared code lands on `main`. Findings one role hands another go in `docs/handoffs/`. Experiment outputs live under
`runs/`, a symlink outside the repo. `AGENTS.md` has the working rules.

## Reading order

1. This page, then [GOALS.md](GOALS.md) for what the project is currently trying to find.
2. The [simulator guide](simulator-guide/) for how measured-ICE replay works, section by section.
3. [FRONTIERS.md](FRONTIERS.md) and the [candidate ledger](candidates/README.md) for how verdicts are reached and what
   has been tried.
4. [verification.md](agents/verification.md) and [CASE_STUDIES.md](CASE_STUDIES.md) for checking that a replay, or a
   candidate, is doing what it should.
5. The ice and additive overlays and [`docs/additive/`](additive/) for the two plant-based simulators.
