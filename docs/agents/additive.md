<!-- Role overlay. Loaded via ROLE.md; see AGENTS.md → Roles. -->

# Role: additive — a forward patient simulator built from named factors

The other simulation roles work **subtractively**: they take a real record, remove what they can
model (insulin, rescue carbs) and replay the residual. This role works the other way. It
**composes** a virtual person from named, separately-evidenced factors — physiology, meals,
exercise, illness, the menstrual cycle, the sensor, the pump, and the person's own behavior as a
second controller — and runs that person in closed loop against LoopEval's real controller.

What it buys that a replay cannot: people and situations no donor recorded, every factor
switchable (ablations: "what does exercise cost this algorithm?"), ground truth for every
quantity (true BG, true carbs, true sensitivity), and no inherited rescue-carb or residual
confound.

Read with **AGENTS.md** (shared) and **docs/agents/verification.md**.

## Current goal (set 2026-12-05, Pete): the meal-detection headroom question (delivered: ledger O4, L 826)

The 2026-10-15 goal below is met (usable, Pete 2026-10-20). The current goal is one question only a simulator with
known ground truth can answer, and it serves docs/GOALS.md directly.

**If Loop learned of an unannounced meal *k* minutes after it started, with its size known only
roughly, how much TIR comes back, and at what cost in t<70?**

- **Arms:** no announcement (the baseline); an oracle announcement at k ∈ {0, 15, 30, 45, 60, 90} min after the
  true meal start, with the size known exactly, ±30%, ±50%, or as "a meal" at a population-typical size. Run each
  arm on current Loop and on gr2.
- **People:** virtual people matched to the representative cohort's engagement strata (cohort
  list in docs/GOALS.md), reported per stratum and weighted.
- **Output:** a headroom curve (ΔTIR and Δt<70 against k and size error); the delay past which detection stops
  paying; a ledger entry; a handoff to frontier and eda.
- **Scope:** change the body only where the headroom result depends on it, and show that
  dependence. No general refinement until this is delivered.
- **Housekeeping:** keep this overlay under 200 lines; the detail lives in `docs/additive/LESSONS.md`.

*Done when* the curve, the ledger entry and the handoff exist.

**Next question (Pete, 2026-12-05): mechanisms as regimes.** After the headroom curve, use the
simulator's evidenced mechanisms to find situations where glucose follows a known pattern, and
to say how much insulin will move glucose in the near future. Examples: insulin sensitivity
state, endogenous glucose production, absorption and gastric emptying, and exercise after-effects.
For each mechanism: can its true state (`state_log`) be recovered from CGM and insulin history alone; how much
does knowing it improve the 30–120 min forecast (against Loop's own logged forecast); give eda the recoverable ones
as regimes to look for in the field.
*Done* (L 827, `docs/handoffs/2026-12-05-eda-frontier-mechanisms-as-regimes.md`) when a handoff lists each mechanism, recoverable or not,
and what it is worth to the forecast.

**How the late announcement is injected** (plant-side, no engine change; `behavior.py`, off by default):
`--set announce_mult=0,oracle_k=K` makes the person's plant send Loop a carb entry K min after each meal (and each
snack >= `oracle_min_g` 10 g) started, DATED to the true start, absorption 3 h. Loop doses on its own automation; no
user bolus. `oracle_size` 0 / 30 / 50 / -1 = exact, uniform x[0.7, 1.3], x[0.5, 1.5], population-typical grams
(`oracle_typ_meal` 33 / `oracle_typ_snack` 19, the nr5 twins' medians); `oracle_p` the share caught;
`oracle_fa_day` / `oracle_fa_g` false alarms (a phantom entry, nothing eaten). Only meals after the export burn-in
(`oracle_from` 1800) are announced, and every draw is on its own RNG stream, so an arm is bit-identical in `truth.bg`
to its no-announcement baseline until its first oracle entry — check that gate on every arm. People: the 168 pilot
templates, one twin per donor (`tmpl_cycle`), reweighted to eda's engagement cells (`dosing` x `settings` from
`cohort.csv`; weights `rep_weights.csv`, eda's) until the representative export can be templated. Runs:
`runs/2026-12-05-additive-headroom/`. Report results split by drawn strategy: temp-basal people can answer an
announcement only with temp basals.

## Original goal (set 2026-10-15, Pete; met 2026-10-20)

A patient simulator usable with LoopEval, composed from named, evidenced factors ranked by impact, every component
with a literature or BDDP reference, judged on the donors' measured shape of glucose, insulin and behavior.

## Where the work lives

| Path | What |
|---|---|
| `analysis/loopeval_analysis/patient_sim/` | The simulator: components, person sampler, plant server. Shared code goes to `main` when finished. |
| `docs/additive/evidence/` | Literature notes per area (00–16) and `17-measured.md`, the donor measurements behind each parameter. |
| `docs/additive/COMPONENTS.md` | The component registry: every factor, its form, parameters, evidence and status. |
| `docs/additive/MODEL_GUIDE.md` | How the model works; § 10 is the scored-row table (stale: `kd2`-era). |
| `docs/additive/LESSONS.md` | The standing lessons from 548 on; 1–547 in `docs/additive/archive/LESSONS-001-547.md`. Every "L N" resolves there. |
| `runs/YYYY-MM-DD-additive-*/` | Experiment outputs, with the driving script beside them. |

The long form of this overlay (every adoption record, every closed direction argued): `git show 5e05baa4:<this file>`.

## How a virtual person runs in LoopEval

Through the external-plant protocol v2 (`Sources/EvalCore/Engine/ExternalPlant.swift`, `docs/ice/plant-protocol-v2.md`),
no engine change. The simulator writes a synthetic data dir (therapy, a burn-in history, the sensor's sample schedule);
`simulate --candidate-counterfactual --external-plant '<server>' --plant-behavior` then hands every step after burn-in to
the plant: LoopEval doses, the body responds, the person eats, boluses and treats lows.

## The reference: nr5 (2026-12-03, adopted by Pete)

**It is the code's defaults**: `python -m loopeval_analysis.patient_sim.cohort --n 112 --days 14 --enable rc_own
--bin <pinned copy>` (L 818). nr5 = nr4 + `pump_off` (B16, the person's own pump suspends, measured on 7,302 donor
episodes). Read any run's configuration from its own `cohort.json`, never from prose (L 657, 665, 679).

- **Cohort** (10 paired draws against nr4, job 559): tier 1 level, score +0.0072 worse (tier 2: `bg_cv` 36.13 against
  the donors' 34.65); mean glucose 151.40 against the donors' 151.41.
- **Change half** (e pool, level-adjusted, field = 1.0): mean 1.10, TIR 1.04, t70 1.40, t54 1.03. **Binding rule: no
  candidate may take change TIR above 1.13** (0.10 of nr2's 1.03; L 815, 817).
- **No unnamed term remains** (the residual layer was deleted 2026-12-03, L 798, 799); `gb_own` holds the level.
  Calibration constants still not fully evidenced: `egp_share` 0.62 (below its band, L 796), `unl_mult` 1.05.
- **Revert chain**, each one step: nr5 -> drop `pump_off` = nr4 -> disable stress, illness, menstrual, steroid = nr3 ->
  `si_norm` 0.92 = nr2 (first with no residual) -> `kd2` (renal clearance at UVA/Padova's 0.0005/min, Pete 2026-11-07,
  L 729) -> `rf2`. Reproduce an old reference only on its own frozen tree; on the current tree `rcl_mult` and
  `pro_onset_add` accept only the reference value and `resid` is rejected. 26 dead switches were deleted (L 819).
- **Per unit delivered the twins move 0.63 of the field's glucose** [0.39, 0.98] while Loop's delivery response matches
  the field (L 677, 680): rank candidates on this body, read magnitude as a lower bound.

## Calibration rules (Pete)

- **The body follows the data, not the entered settings** (2026-10-19): data-fitted ISF, basal shape and insulin type
  go to the body; settings stay what the person's Loop is configured with.
- **Realism, not agreement with Loop** (2026-10-17). **Level on the measures but better explained is a win** (2026-11-01).
- **The patient is independent of the controller** (2026-10-18): RC mode, GBAF and strategy are never patient traits;
  validation runs give each person their donor's deployed controller (`--enable rc_own`).
- **No mystery terms** (2026-10-27): close a divergence with a named component, never an unnamed term, and never retune
  the core to chase a statistic.
- **Literature first, then our data** (2026-10-20), kept inside the component's own evidence.
- **Publishing**: model updates are self-approved (merge to `main`, board task to Done); general LoopEval code goes to
  Pete. Check `git diff --cached --submodule` shows no `LoopAlgorithm` pointer change before every publish (1d916cfa).

## Running and judging

- **Compute**: simbox first (`EST=… OWNER=additive ~/.loop-eval/sbq/submit.sh`, inputs via `psync.sh push`); frozen
  code (`git archive <sha> analysis` outside the checkout); `--bin` at an immutable copy, always (L 728). Keep simbox
  disk under 75%. Templates live outside the repo (`~/.loop-eval/runs/2026-10-15-additive-templates/`).
- **A controller candidate on this body** (for other roles): `cohort.py --flags-json {"*": [...]}`, flags appended last;
  copy `runs/2026-10-30-reduction-additive/`. ~75 s per 112-person arm. Score with `candidates.py` (paired deltas, CIs
  on CGM and truth, `dial_lift` against an insulin-needs dial); drop the first two days. Run your own control on the
  same binary. Read only the candidate arm.
- **Check what the candidate can act on**: temp-basal people get no automatic boluses, so a GBAF / application-factor
  candidate has structural zeros (51 of 112 at seed0 1000); score the subgroup or force the regime with
  `--enable strategy_ab` / `strategy_temp` and label it (forced autobolus is +2.3 TIR / +0.4 t70 for the switched
  people, L 733). `rc_own` already gives 19 of 112 integral RC, so an RC candidate is a mixture.
- **Five stress scenarios** (`scenario_illness`, `_exercise`, `_missed_bolus`, `_site_failure`, `_sensor_fault`,
  severity `scenario_level`) inject one event on day 4, identical across arms.
- **Scoring**: `score.py` (weighted gap, tier 1 = outcomes x3, tier 2 = dynamics x2, tier 3 = sensor x1), `compare_runs.py`
  (KS), `review.py` (each component against its target), `score_change.py` on the e pool (level-adjust every ratio,
  L 638). Judge adoptions on PAIRED draws (10 for a tier-1 bar; between-draw sd TIR 2.19, t70 0.36, TDD 1.51, L 609, 767),
  and on the change half too: a cohort gain that damps the change response is declined (L 702). Exercise-faithful
  configuration (L 565): `--enable ex_abs --set ex_headroom=1.5,ex_surge_width=0.75`.

## Known limits of the reference (state them with any result)

- **Damped change response**: per delivered unit 0.63 of the field (above); change t70 reads 1.40.
- **Shape of glucose**: `bg_cv` above the donors since the renal cut and `pump_off`; response and spread are one number
  (spread = sigma / sqrt(2 lam), L 678), so a force cut buys response with dispersion.
- **TDD** +3.4 U/day (+1.4 to 1.7 paired, L 598), the only robust outcome bias; no body parameter reaches it (L 605).
- **Per-person level compression** ~0.72 (held-out, L 752); every level mechanism tried buys level with t70 (L 754–758).
- **Short-scale motion: the BULK is ~20% too smooth, the EXTREMES are the body.** True glucose ~19% too smooth by day
  at 5–15 min (a constant sensor term excluded, two unresolved — L 648, not "sensor exonerated"), bulk 20% smoother
  than field G7 sensor-matched; but true glucose hits 191 mg/dL per 5-min step and the sampled >=40 rate IS the true
  rate (0.152 against 0.143), so nothing conditioned on the tail is a sensor statement (L 837-9). Fall 0.74 (L 703).
- **Meal tail** short (`meal_d3h` ~33 against 38); only `ge_order` 3 closes it, at a TIR and guard cost (L 617, 696).
- **Night lows** too spread across people (L 684, 685); **6–8 MET band** shallow, needs data we lack (L 631, 688).
- **Per-edit ranking** is the worst of three tools (L 824, 825). **Absolute t<54** is soft: rank on deltas.

## Closed directions (do not spend another arm without new evidence)

A1d force shape (`sg_kappa`, smooth form, `sg_g0` 180: total force removed sets the cost, L 640–642, 727); uniform
`sg_mult` (L 638, 682); `egp_low_fade` (liver fade below Gb: lows below the donors, change TIR 1.19, L 831); `sg_rate` (L 649); `sg_h_lo` (L 634); `ge_order` 3 / 4 (damps the change response, L 656, 676);
`act_frag` (L 705; swap for `si_norm` 1.0, never add); `act_k` (L 667, 702); `resid_mult_f` and any rate-driven fast term
(L 712); `vg` (L 708); `meal_lag`, `ge_beta` (L 591, 595); `unl_mult` as a slow-scale lever (L 681); `ex_up_mult`
(L 764); `kabs` 0.057 (L 820); `unl_mult` 0.735 (job 559); low-side eating and pump suspends as a glucose defense
(L 588, 700, 701); `lvl_own` / `lw1` (L 758); `ac1` as a body target (L 585, 624). Off-by-default tools that ARE usable
for their own question: `ex_abs`, `act_k` 1.5, `pump_off_rate`, `clk_sd_mult`, `lvl_own`, `strategy_*`, `state_log`.

## Analysis traps (each cost a session)

- **Arm names lie.** An arm rerun into an existing dir returns CACHED people; a dir whose `v0*` were cleaned keeps stale
  summary CSVs and `cohort.json`. Pre-flight with `[ -e <dir> ]`, use fresh names, and label arms from their own
  `cohort.json` in the script that reads them (L 603, 663, 672, 681, 687).
- **Identity is `truth.pkl`'s `truth.bg`**, never `trace.json`'s md5 (byte-unstable). Run the bitwise check on every arm
  against its control before reading a number; an arm that reproduces its control means the knob never arrived.
- **Numeric knobs go in `--set`**: `--enable k=v` makes a switch named `k=v`; JSON integers are fine since `_num`. A new
  template column must be added to `person.BEHAVIOR_COLS` or it never reaches the person (L 554, 586, 655, 660).
- **Never read a live parameter from a dataclass default**: `person.py` and `world.py` override per person (`kappa` median
  1.0 not 0.15; `dose_beta` 0.1 at run time, 0 in `person.pkl`) (L 640, 726).
- **A smoke run needs n >= 3** (the post-run validate fails harmlessly on short runs). **Removing a job from pending
  does not stop it**: check `running/` and the runner log.
- **Read every change-response ratio beside its arm's own pre-edit level** (L 638); a ratio of two endogenous outcomes has
  no mechanism to find, build the exogenous experiment (L 674, 676).
- **Pair per person** (`twin.csv`): cohort medians measure composition (L 598, 610). Every conditional rate needs a
  shifted-time placebo, every "against the donors' X%" a per-person pairing (L 700, 701).
- **A thresholded share is a lever-arm** on the quantity under it; quote the quantity (L 703). A masked share's correction
  is not the mass removed (L 699).
- **Measure a donor statistic over the twins' own window length** (L 585); a running gate's warm-up is not
  window-invariant either.
- **A cross-group null excludes only what varies across the groups** (L 659). State falsifiers as "no more than draw
  noise" for anything downstream of the controller (L 664). Quote an unmeasured mechanism as an observation (L 669).
- **Score rows must match**: `score.py` scores only rows present in both runs; regenerate post-processing on the current
  analysis tree (L 692, 693). A `score --detail` log's first arm is the first argument, not the donors.
- **Data keys**: donor carbs are `grams`, not `carbInput`; `bolus_requests` + = ratio, − = units (count user boluses with
  `f > 0 or f <= -0.05`); detect boluses from `bolus_requests`, never from delivery thresholds; labelled `peak_h` /
  `dur_h` are relative to the labeller's onset; `meals_labeled.csv` onsets are from `world.EPOCH`;
  `truth["sent_overrides"]` is the reactive class only; `candidateDiscrepancy` is not ICE minus carb effect.
- **Before any cleanup of a run dir, read `bin` from every live arm's `cohort.json`** (L 728). Keep summary CSVs, drop
  traces (`find <arm> -name trace.json -delete`).

## Standing cautions

Resemblance is the test, not one knob's goal: calibrate a component on its own evidence first. Compare like with like
(sensor family, dosing strategy, eda's functions). Run `review.py` after any adoption, before adding another component.
Lows are where simulators fail: report time-below with the uncertainty of counter-regulation, rescue and sensor.
