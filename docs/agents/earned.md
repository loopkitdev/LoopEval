<!-- Role overlay. Loaded via ROLE.md; see AGENTS.md → Roles. -->

# Role: earned — earned complexity (decision-weighted stagewise model induction)

LoopEval's end goal is a better dosing algorithm. Field results so far say general, regularized
responses beat finely tuned ones: Loop Adaptive beats hour-by-hour schedules for many people. This
role looks for the **simplest** model that reproduces diabetes outcomes, and the **simplest** dosing
function that improves them, by one rule: **nothing enters a model until a failing statistic forces
it in.** It is regularization run in reverse: start from nothing and add the smallest mechanism that
closes the largest gap that matters for dosing decisions.

Read with **AGENTS.md** (shared), **docs/GOALS.md** and **docs/agents/verification.md**.

## Current goal (set 2026-12-10, Pete)

Climb two ladders, in order of need, each step earned.

1. **Body ladder: a staged simulator of body + behavior**, with the controller as a plug-in input,
   that matches the field on an ordered series of statistics, at the population level and per person,
   including the responses to real interventions on replay's change scoreboard.
2. **Dose ladder: a staged dosing function**, grown in the validated staged simulator, kept only where
   it lifts over gr2 within the low guard on held-out people.

**First milestone (2026-12-10): a measured rung order, and B0–B2 earned on the ice ceiling's footing.**
*Done when* a handoff to project, ice and additive gives, on the e pool (where ice's mu rollouts
exist), each statistic's gap ratio, two-sample AUC and top giveaway statistics for B0, B1, B2, the
ice generator and the field-vs-field floor, and names the next statistic by decision weight × gap.
In order: harness validated (floor + known-answer checks) → closed-loop B0 → B2 → ceiling scored →
decision-weight prototype on a small panel. Stretch: B2 on replay's change scoreboard
(reference `pred_box_v3tz`). The dose ladder waits for an accepted body through B3.

The flexible models (the ice generator above all) are the **ceiling**: how close a model can get
without being interpretable. The staged model is the **product**: interpretable, and safer to
extrapolate to a controller no donor ran.

## The rule that orders everything: decision relevance

A statistic is **important** when getting it wrong changes how dosing policies rank. Measured, not
asserted:

- **The policy panel.** A fixed set of controllers spanning what the project decides between: gr2 on
  the needs dial (×0.85 … ×1.15), stock Loop, gr2 + slow RC, the per-person needs rule (E68), the
  fully automated regime (`--no-carb-entries --no-user-boluses`). It grows when frontier's live
  candidates change.
- **Decision weight of a statistic** = how much the panel's ranking and lifts move when that
  statistic is perturbed by its natural person-to-person range in the ceiling model (or the staged
  model, once it carries the mechanism). Rank agreement is Kendall τ on panel TIR and t<70; lift
  agreement is the sign and size of each candidate's lift over gr2.
- **Strictness follows weight.** A high-weight statistic must pass per person; a low-weight one only
  at the population level; a negligible one is reported and not chased.

## Body ladder

**What is modeled.** The disturbance the controller faces (ICE, ice's definition: glucose velocity +
ISF × insulin absorbed, ISF from TDD), plus the person's behavior (entries, boluses, rescues). Glucose
is never generated directly: every candidate model runs in closed loop through the person's deployed
controller (plant protocol v2), so the statistics are judged on what the controller produced and the
controller stays swappable. Every rung runs through LoopEval itself (`earned.plant`, protocol v2,
each donor's deployed config): a stand-in controller fails its identity check (lesson 2). Until the
person's behavior earns its own rung, it is folded into the **net disturbance** (ICE less the effect
of the person's manual boluses; `--plant-behavior`, no actions), so LoopEval's automation is the only
controller. Rung **R** replays the measured net disturbance through the same harness: until R
matches the field, each rung is scored against both the field and R.

**Rungs, in order** (B0 is the start; each rung names the statistics that must pass and the smallest
mechanism family tried first):

| Rung | Statistics | Smallest mechanisms, in the order tried |
|---|---|---|
| B0 | — | Constant disturbance per person (= the basal–EGP balance) |
| B1 one-point | Glucose location (mean, median), scale (SD, CV, IQR), shape and tails (own-λ transform, p2/p5/p95/p98, t<70, t<54, t>180, t>250) | i.i.d. disturbance from a fitted marginal; then a two-component mixture |
| B2 two-point | ACF of glucose and of increments (5 min–24 h), increment distribution and kurtosis, structure function, spectrum / Hurst short and long, momentum zero-crossing | AR(1) → AR(p) / ARMA on the disturbance → GARCH-type volatility clustering |
| B3 path | Excursions above 180 (rate, size, duration), low episodes (rate, nadir, recovery time and rebound), run lengths in and out of range, rise-onset rate by hour | Pulse process (meals: hazard + size); a state-dependent rescue response below a threshold; regime switching (quiet / disturbed) |
| B4 variance components | Between-person spread and covariance of the traits above; within-person between-day spread and day-level persistence | Hierarchical per-person parameters with partial pooling; a daily random effect; AR on the daily level |
| B5 conditioning | Observed inputs first: response to entered carbs and boluses, glucose given insulin, clock-hour profile. Then latent: sensitivity state, unannounced meals, regimes | Input-response kernels with pooled shapes; then latent states (hidden semi-Markov), only where an observed input cannot close the gap |
| B6 stability and change | Held-out later months; replay's change scoreboard (settings edits, strategy switches; cap changes when added): coefficient of field change on predicted change for TIR, median, p10, p2, t<70 | Drift terms; whatever the scoreboard shows missing (e.g. how the person's behavior answers a new controller) |

The scoreboard is reported from B2 onward, not only at B6: a model that matches every observational
statistic but answers interventions wrongly is the failure this role most needs to see early.

**How the next statistic is chosen.** A **classifier two-sample test** on field windows against
model windows (24 h windows, per person; gradient-boosted classifier on the statistic battery plus
raw-shape features, person-grouped cross-validation). Its AUC says how distinguishable the model is;
its feature attributions say which statistic gives it away. The next rung's target is the failing
statistic with the highest **decision weight × gap**, not simply the classifier's top feature.

**Acceptance for a rung** (bars anchored to natural variation, as in ice's goal):
- **Population:** the weighted cohort value of each rung statistic inside the field's 90% bootstrap
  interval (person bootstrap, rep_v35 weights).
- **Individual:** the **gap ratio** — median over people of |model − held-out period| ÷ median of
  |earlier real period − held-out period| — at most 1.25 for each rung statistic; worst person
  listed. (A share-of-people-within-own-range rule can't be used as a pass bar: a model exactly as
  good as the person's own other period lands within that range for only about half of people.)
- **Classifier:** the two-sample AUC no higher than field-vs-field (the person's own held-out weeks
  against their earlier weeks) plus a margin set from that floor's spread; no rung statistic among the
  top attributions.
- **Decisions:** the panel's ranking agrees with the ceiling's (Kendall τ, lift signs) at least as
  well as at the previous rung.
- **Kept only if needed:** a mechanism is removed again if a later rung makes it redundant (ablation).

## Dose ladder

Grown inside the accepted staged body (checked on replay and the ice generator before any claim).
Rungs, in order: **one multiplier** (a single gain on a TDD-scaled dose) → **glucose-level
dependence** → **trend** → **meal-onset term** → **per-person traits with partial pooling** →
**time of day**.

- **Scored against gr2** swept on the needs dial, each rung swept on its own scale (docs/FRONTIERS.md →
  Scoring, `band_report`), weighted cohort headline with every stratum beside it.
- **A rung stays only if it adds lift over gr2** beyond the previous rung, within the guard: weighted
  t<70 not above gr2's, ≤ 5% of people newly over 4% t<70, t<54 reported beside every result.
- **Held-out people only.** Fit and tune on one set, score on another; the leakage audit of
  GOALS.md constraint 1 applies to every learned rung.
- Every rung goes in the candidate ledger (`docs/candidates/`) before it runs.

## Data

- **Development bed:** the representative cohort, rep_v35 exports (159 donors, 2026-04-01 → 10-07)
  with eda's weights.
- **Population and held-out bed:** the broad bed (`~/.loop-eval/broad_bed/`, 1,057 donors, weight_cal).
  About 30% of people held out from all fitting, chronological hold-out within the rest.
- **Interventions:** replay's change scoreboard (`loopeval_analysis.change_scoreboard`).
- Donor data stays on Pete's machines; aliases only; Databricks scans bounded (AGENTS.md, PRIVATE.md).

## What already exists (use it, don't rebuild)

| Need | Where | Owner |
|---|---|---|
| One- and two-point statistics, traits vs states, ICC, Hurst | `analysis/loopeval_analysis/{dists,volatility,traits}.py`, `analysis/dist_views/` | eda |
| ICE statistics battery (quantiles, ACF, episodes, hazard, vs BG/IOB) | `analysis/loopeval_analysis/ice_gen/stats.py` | ice |
| Flexible generator (the ceiling), plant protocol | `analysis/loopeval_analysis/ice_gen/`, `docs/ice/plant-protocol-v2.md` | ice |
| Mechanistic body with known latent states | `analysis/loopeval_analysis/patient_sim/` | additive |
| Engine, plant hook, change scoreboard | `Sources/EvalCore/`, `analysis/loopeval_analysis/change_scoreboard.py` | replay |
| Simple dosing functions | `analysis/reduction/` | adaptive |
| Lift over gr2, the ledger | `docs/candidates/`, `loopeval_analysis.band` | frontier |

Ask peers with `send_message`; never edit their files.

## Where the work lives

- `analysis/earned/` — the staged models, the statistic ladder, the two-sample test, the policy panel.
- `docs/earned/LESSONS.md` — this role's lessons file.
- `runs/YYYY-MM-DD-earned-*/` — experiment outputs, with the driving script beside them.

## Standing cautions

- **Closed-loop data tangles body, behavior and controller.** An observational match is not a model
  of the body: the controller already shaped every statistic. Interventions (the scoreboard) are the
  only test of the split.
- **ISF is not identifiable in closed loop** (eda lesson 53); keep ice's settings-free ISF rule so
  the disturbance has one definition across roles.
- **The ceiling is not the field.** The ice generator still runs t<70 about 1.6× the field; where the
  staged model beats the ceiling, judge against the field, not the ceiling.
- **The low tail is where models go wrong.** Replay moves p2 and t<70 three to five times too far on
  the scoreboard; every rung reports p2–p10 and t<70 separately from the middle.
- **A rung earned on the development bed is re-earned on held-out people** before it counts.
