# LoopEval guide

What the project answers, the three ways it simulates a person, how to run each, how the simulators are checked
against real changes, and how a candidate change earns a verdict. Working rules for agents are in `AGENTS.md`; the
current goal is in [GOALS.md](GOALS.md).

## The question

**What would this dosing change have done to these people?** The change can be to the algorithm or to the settings.
The aim is a number, with uncertainty, before anyone runs the change on their body. The score has two sides: time in
range 70–180 up and time below 70 down. Time below 54 is reported beside every result as a guard.

## The pieces

- **The controller is always the real one.** `loop-eval simulate` runs Loop's `LoopAlgorithm`, or oref through
  `OpenAPSSwift`, every 5-minute cycle: build inputs, forecast, dose, deliver through a pump model. Emulation flags
  reproduce the deployed app where it differs from the package ([loop-algo-classes.md](loop-algo-classes.md)).
- **Data.** Donor exports from Tidepool (ETL in `analysis/loopeval_analysis/tidepool/`) and Nightscout sites. Each
  donor is known only by an alias. Exports are grouped into pools under `~/.loop-eval/`, one folder per person.
- **Output.** Each run writes a JSON trace of both arms step by step. `analysis/loopeval_analysis/` scores and plots.

## Three ways to simulate the body

The controller is the same in all three. What differs is what supplies glucose after the candidate doses.

| | Measured-ICE replay | ICE generator | Additive simulator |
|---|---|---|---|
| The body | the person's measured month, replayed | a neural model trained on the donor pool | named, evidenced components |
| The person's reactions | fixed as recorded, except low treatments | generated from the simulated state | generated from traits |
| People | the real donors | enrolled donors | simulated twins of donors |
| Situations nobody recorded | no | partly | yes |
| Cost | cheap, deterministic | GPU training, several seeds | CPU, many draws |
| Front door | `simulate --candidate-counterfactual` | `scripts/gen/gen.py run\|score` | `python3 -m loopeval_analysis.patient_sim.cohort` |
| Detail | [simulator-guide/](simulator-guide/) | [agents/ice.md](agents/ice.md) | [additive/MODEL_GUIDE.md](additive/MODEL_GUIDE.md) |

1. **Replay.** ICE (insulin counteraction effect) is everything that moved glucose that modelled insulin did not.
   Replay measures it from the record and applies it under the candidate's doses:
   `BG[t+5] = BG[t] + observed ICE[t] + insulin effect(candidate doses)`. With the field's own doses it reproduces the
   record exactly, which is the identity the engine is tested on. Meals and exercise stay where they were; since
   2026-12-11 the body treats its own lows at the person's own trigger level and size (`--low-response trigger`).
   `simulate --decision-time-replay` is the non-simulating sibling: it only recommends, on the real history, and is
   the tool for checking that our controller reproduces the field's decisions.
2. **ICE generator.** Produces ICE instead of replaying it, conditioned on recent glucose, insulin and clock time,
   and generates the person's carb entries, boluses and low treatments in response to the simulated state. It
   extrapolates where a candidate drives a person into states the data rarely visited, and a new person must be
   enrolled against held-out days first.
3. **Additive simulator.** A forward model of physiology, meals, exercise, sensor, pump and behavior. True glucose,
   carbs and sensitivity are known and any factor can be switched off. Individual twins do not reproduce between
   draws, so read its results as category means, not per person.

Bodies 2 and 3 plug in through the external-plant protocol ([ice/plant-protocol-v2.md](ice/plant-protocol-v2.md)):
`simulate --candidate-counterfactual --external-plant '<command>' --plant-behavior`. Everything upstream of the body
is the unchanged engine.

## Running them

Donor data and fitted files live under `~/.loop-eval/` and are never committed, so a fresh clone can build the engine
but cannot run these references. A candidate is the same list of engine flags in all three simulators:

| Controller | Flags |
|---|---|
| Current Loop (class 1, deployed) | the defaults plus `--no-mid-absorption-isf --no-gradual-transitions-gate --legacy-rc-decay` |
| Class 2 (LoopAlgorithm package) | the defaults; in a replay whose baseline is class 1, `--candidate-class2` |
| gr2 (the baseline candidates are built on) | class 2 plus `--candidate-sigma-band-k 1.0 --candidate-sigma-band-cob-gate --candidate-sigma-band-guard-only --candidate-postlow-rc-rise-scale 0.3 --candidate-postlow-window 720 --candidate-runway-fraction 0.7 --candidate-runway-cob-gate --candidate-runway-bg-min 150 --candidate-runway-cob-fade-g 20` |
| gr2 + slow RC B (gain 0.10, clip 3) | gr2 plus `--candidate-slow-rc-tau-min 1440 --candidate-slow-rc-gain 0.1 --candidate-slow-rc-clip-mgdl 3 --candidate-slow-rc-min 0.7 --candidate-slow-rc-max 1.3 --candidate-slow-rc-schedule-feed --candidate-slow-rc-window-min 4320` |

B is not slow RC as shipped in LoopAlgorithm (gain 0.05, no clip). Always give an arm and its control the same
immutable copy of the engine (`cp .build/release/loop-eval ~/bin/loop-eval-<sha>`).

**Replay**

```bash
swift build -c release
$B simulate --data-dir ~/.loop-eval/rep_v33/full/<alias> --start 2026-09-01 --end 2026-09-08 \
  --no-mid-absorption-isf --no-gradual-transitions-gate --legacy-rc-decay \
  --candidate-counterfactual --candidate-class2 <gr2 flags> --trace-out gr2.json
cd analysis && python3 -c "from loopeval_analysis.scoring import score_counterfactual as s; print(s('../gr2.json'))"
```

- Each export carries its donor's required flags in `replay_config.json`; `simulate` warns when any is missing, and a
  warning means the numbers are not faithful.
- For a Nightscout site, build the overlays first (`loopeval_analysis.outage`, `cgm_gaps`,
  `reconstruct_carb_history`, `override_targets`, each `from-nightscout`) and pass `--outages-csv`,
  `--cgm-stale-guard-min 5`, `--carb-revisions-json` and `--apply-overrides --override-targets-json`. Keep the URL in
  a shell variable, never in a committed file.
- Beds: `rep_v33` (the representative cohort) and the broad bed. `loopeval_analysis.one_setting` places a candidate's
  dial and reads the central, stress and no-entry cases under the GOALS guard.

**ICE generator.** The reference is five trainings read from the bundle `~/.loop-eval/gen-mu`, which holds a frozen
copy of the plant code: a change to the checkout's plant does not reach a run until the bundle is rebuilt.

```bash
S=0 RUN_DIR=~/.loop-eval/runs/<date>-<topic> ARMS=stock,gr2 DONORS=<alias>,<alias> SEEDS=1 PAR=6 \
  python3 scripts/gen/gen.py run
S=0 RUN_DIR=<same> ARMS=stock,gr2 DONORS=<same> python3 scripts/gen/gen.py score   # → RUN_DIR/scores_<TAG>.csv
```

- Needs a Python with torch. Built-in arms: `stock`, `gr2`, `B`, `gr`; others come from an `ARMS_FILE`.
- Each donor runs its held-out last 28 days. A donor missing its profile, export or steps file is skipped silently,
  so check the printed donor count. Run `S` = 0 and 1 at least; read the `_c` (clean-time) score columns.

**Additive simulator.** The reference is the code's defaults with `--enable rc_own`.

```bash
cd analysis
python3 -m loopeval_analysis.patient_sim.cohort --n 12 --days 14 --seed0 1000 --enable rc_own \
  --controller loopalgorithm --flags-json gr2.json --bin $B --out <fresh dir>/gr2
```

- `--controller loop-main` is current Loop. A candidate is `--flags-json` with `{"*": [flag, …]}`. Numeric body
  settings go in `--set k=v`; `--enable` takes switch names only.
- Use a fresh `--out` per arm and `--n` of 3 or more. Score paired per-twin deltas against the insulin-needs dial with
  `python3 -m loopeval_analysis.patient_sim.candidates <baseline> <dial ×0.95> <dial ×1.05> <arm>`.

## Fidelity first

No simulated outcome counts until replay reproduces the real system: a faithful configuration per donor, forecasts
matching the field by worst case, then doses, the identity check and the reference traces
([agents/verification.md](agents/verification.md)). To see what the simulator and a candidate do around one event,
plot it ([CASE_STUDIES.md](CASE_STUDIES.md)). Most wrong answers here came from inputs, not physics.

## Natural experiments: checking the simulators against real changes

Fidelity shows replay reproduces a month as it happened, not that it predicts what happens when dosing changes. The
donor record holds real changes: settings edits of at least 10% held two weeks or more, and switches of dosing
strategy. For each, simulate 14 days before and after on the old and new settings; the prediction is scored from the
pre-edit window against the field change minus the change on matched settings-free days from other people. A fixed
30% of people are held out. Method and results: [credibility/](credibility/), with the current numbers in
[credibility/prediction-scoreboard.md](credibility/prediction-scoreboard.md).

The field change contains the dosing effect plus every other real-world change; a prediction contains only the first.

| Measure | Answers | Usable? |
|---|---|---|
| Correlation of predicted with field change | Ranking | Yes, but lowered by the extra terms: about 0.5 is near the ceiling |
| Mean predicted against mean field | Bias | Yes |
| Slope of field regressed on prediction (1 = right-sized) | Scaling | Yes. Fit in this direction only, and state the predictor's own run-to-run spread |
| Intercept of that fit | What appears at every event whatever was predicted | Yes; a change the model cannot see lands here |
| Ratio of predicted spread to field spread | Nothing | No. A correctly sized tool must show the smaller spread |

**Current position** (held-out people):

- **Replay** ranks the TIR change best (r +0.50) and, with the default low-response body, sizes the change in time
  below 70 about right (slope 0.73). It understates the mean TIR gain (+0.7 against +2.9) and cannot see a carb-ratio
  edit at all, because it gives the person's manual boluses as recorded. Strategy switches remain a gap.
- **The ICE generator** ranks the change in time below 70 best (r +0.51) but predicts a rise in lows where the field
  shows a small fall, traced to bolus timing.
- **The additive simulator** ranks weakest (r +0.35 TIR, +0.23 time below 70), overstates the low side by about a
  third and predicts almost no TIR change.
- **No tool predicts a change in time below 54 better than "no change".**

So: rank candidates on the change in TIR and in time below 70 from replay and the generator; treat the size of a TIR
gain as a floor; name the body beside any low-side number; and give no verdict where the tools disagree on the
direction of time below 70.

## How a candidate earns a verdict

1. **Write it down first.** A ledger entry ([candidates/README.md](candidates/README.md)) with status `planned`, and
   the bar it must clear, before the run.
2. **Express it in the forecast or the target,** not as an override of the dose (`AGENTS.md` → Design principle).
3. **Beat the dial.** Compare against the reference swept on **insulin needs** (`--candidate-insulin-needs f`: basal
   ×f, ISF ÷f, CR ÷f), which any user can already turn. An ISF-only sweep is a weaker baseline and overstates gains.
4. **Run it on a cohort, paired,** each donor replayed as deployed, with bootstrap intervals over people, the worst
   donors, and the split by typical glucose. A single-donor or single-window win is a hypothesis.
5. **Cross-check across the simulators,** as above.
6. **Robustness:** the full date range, both directions of the dial, the alternative manual-bolus handling, and
   insulin on board at the crossing of 54.

New candidates are built on and scored against gr2 (guard and runway: a volatility-aware lower forecast band, a
post-low cut to retrospective correction, and a correction reserve), which is in the LoopAlgorithm experiments PR.

### Scoring

**A candidate is an improvement only if, with the insulin-needs dial free to move, it reaches an operating point
better on both axes than the best the reference sweep can do:** more TIR and fewer lows. Lows are time below 70 for
cohort results; the older single-donor entries used time below 54. Re-tuning is allowed; movement along the shared
curve is not credited.

- **Cohort results** go through `loopeval_analysis.one_setting`: one setting per candidate, placed where every
  announcing group holds weighted time below 70 at or under current Loop's and at most 5% of people newly over 4%.
- **Single-donor sweeps** use `loopeval_analysis.band.band_report`: both arms swept on insulin needs and judged in
  the operating band (the validated setting ±0.1, against the reference at ±0.2), with a paired weekly block
  bootstrap. A candidate point is never dominant if its lows exceed the worst lows of the in-band reference.
- **Lift** (`frontier.lift`) is the signed distance from a candidate point to the reference curve with each axis
  scaled by the curve's span: positive is better. It is not comparable across references of different extent. Look
  at the plot (x = TIR, y = time below 54, up is worse) before believing the number.
- Absolute time below 54 is confounded by compression lows, the CGM floor, the modelled low response and inherited
  rescue carbs. Rank on differences within one reference.

## Reading order

1. This page, then [GOALS.md](GOALS.md).
2. The [simulator guide](simulator-guide/) for how replay works, and [agents/verification.md](agents/verification.md)
   with [CASE_STUDIES.md](CASE_STUDIES.md) for checking it.
3. The [candidate ledger](candidates/README.md) for what has been tried.
4. [credibility/](credibility/) for how well each simulator predicts real changes.
