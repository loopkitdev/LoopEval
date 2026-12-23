# Running the three simulators

LoopEval simulates the body three ways: **measured-ICE replay**, the **ICE generator** and the **additive
simulator**. [OVERVIEW.md](OVERVIEW.md) says what each one is for. This page says how to run each one from `main`,
with the setup its owning role treats as the reference. The controller (the engine, its flags, the candidate) is the
same in all three; only the body changes.

The donor data and fitted files live under `~/.loop-eval/` and `~/frozen/` on the project machines. They are real
people's medical data and are never committed, so a fresh clone can build the engine but cannot run these references
without them.

| | Replay | ICE generator | Additive |
|---|---|---|---|
| Front door | `loop-eval simulate --candidate-counterfactual` | `scripts/gen/gen.py run\|score` | `python3 -m loopeval_analysis.patient_sim.cohort` |
| People | the real donors | enrolled donors | virtual twins drawn from donor templates |
| Owner | simulator ([agents/simulator.md](agents/simulator.md)) | ice ([agents/ice.md](agents/ice.md)) | additive ([agents/additive.md](agents/additive.md)) |
| Lessons | [simulator/LESSONS.md](simulator/LESSONS.md), [simulator-guide/](simulator-guide/) | [ice/LESSONS.md](ice/LESSONS.md) | [additive/LESSONS.md](additive/LESSONS.md), [MODEL_GUIDE](additive/MODEL_GUIDE.md) |

## The controllers

The same flag lists work in all three simulators.

| Name | Flags |
|---|---|
| Current Loop (class 1, deployed) | the defaults plus `--no-mid-absorption-isf --no-gradual-transitions-gate --legacy-rc-decay` |
| Class 2 (LoopAlgorithm package) | the defaults; in a replay whose baseline is class 1, `--candidate-class2` |
| gr2 (the baseline candidates are built on) | class 2 plus `--candidate-sigma-band-k 1.0 --candidate-sigma-band-cob-gate --candidate-sigma-band-guard-only --candidate-postlow-rc-rise-scale 0.3 --candidate-postlow-window 720 --candidate-runway-fraction 0.7 --candidate-runway-cob-gate --candidate-runway-bg-min 150 --candidate-runway-cob-fade-g 20` |
| gr2 + slow RC B (gain 0.10, clip 3) | gr2 plus `--candidate-slow-rc-tau-min 1440 --candidate-slow-rc-gain 0.1 --candidate-slow-rc-clip-mgdl 3 --candidate-slow-rc-min 0.7 --candidate-slow-rc-max 1.3 --candidate-slow-rc-schedule-feed --candidate-slow-rc-window-min 4320` |

B is not slow RC as shipped in LoopAlgorithm (gain 0.05, no clip).

## 1. Measured-ICE replay

```bash
swift build -c release
cp .build/release/loop-eval ~/bin/loop-eval-$(git rev-parse --short=8 HEAD)   # an immutable engine
B=~/bin/loop-eval-<sha>
$B simulate --data-dir ~/.loop-eval/rep_v33/full/<alias> --start 2026-09-01 --end 2026-09-08 \
  --no-mid-absorption-isf --no-gradual-transitions-gate --legacy-rc-decay \
  --candidate-counterfactual --candidate-class2 <gr2 flags> --trace-out gr2.json
cd analysis && python3 -c "from loopeval_analysis.scoring import score_counterfactual as s; print(s('../gr2.json'))"
```

- Each export carries its donor's required flags in `replay_config.json`; `simulate` warns about any that are missing.
  The three class-1 flags above are those flags for a donor on deployed Loop.
- The body's low response defaults to the person-fitted trigger (`--low-response trigger`, its fit in each export's
  `low_response_trigger.json`). It predicts the size of changes in time below 70 about right
  ([credibility/prediction-scoreboard.md](credibility/prediction-scoreboard.md)).
- Beds: `~/.loop-eval/rep_v33/full` (the representative cohort) and the v35 broad bed. The one-setting scorer,
  `analysis/loopeval_analysis/one_setting.py`, places a candidate's dial and reads the central, stress and no-entry
  cases under the GOALS guard.

## 2. ICE generator

The reference is **mu**: five trainings, `icegen_v32oc{S}TcB2FGUCGLBGGSKaLKELpssq9lki` with `S` = 0–4. Its plant
uses an insulin-response gain of 1.25 ramped over 90–160 mg/dL, an own-IOB baseline, per-person mealtimes, meal size
by hour, and a person size scale. Everything it reads is in the bundle `~/.loop-eval/gen-mu`, including mu's own
frozen plant tree in `plant/`. Its `MANIFEST` gives each file's origin and md5.

```bash
git submodule update --init && swift build -c release
S=0 RUN_DIR=~/.loop-eval/runs/<date>-<topic> ARMS=stock,gr2 DONORS=<alias>,<alias> SEEDS=1 PAR=6 \
  python3 scripts/gen/gen.py run
S=0 RUN_DIR=<same> ARMS=stock,gr2 DONORS=<same> python3 scripts/gen/gen.py score   # → RUN_DIR/scores_<TAG>.csv
```

- Use a Python with torch; the plant inherits the interpreter.
- Built-in arms: `stock` (current Loop, class 1), `gr2`, `B` (gr2 + slow RC B) and `gr` (the earlier frozen guard
  and runway). Any other arm comes from an `ARMS_FILE` whose `arm()` hook returns flags and env.
- Each donor runs its held-out last 28 days after one warm-up day, against its deployed controller config. Without
  `DONORS` it runs the donors that are in the bundle's `r2_multipliers.csv`, have a profile in the checkpoint, and
  have both `full/<alias>/` and `steps/<alias>.parquet` in the pool — a donor missing any of the three is skipped
  silently, so check the printed donor count against the number you expected.
- Scores per donor, arm and seed: `cgm_` and `true_` TIR, t70, t54 and mean (read the `_c` clean-time columns),
  insulin, and plant IOB at crossings of 54.
- Optional env: `RECIPE` (`mu`, the default, or `v32`, the earlier bundle `~/.loop-eval/gen-v32`, kept so older results
  reproduce), `GEN_DATA` (the bundle), `ICE_ROOT` (the donor pool, default `~/.loop-eval/ice_v32`), `BIN` (the
  engine, default this checkout's build).
- Run `S` = 0 and 1 at least, and every arm being compared with the same engine and bundle.
- The bundle and the donor pool must be copied to any machine that runs it.
- The simulated body reads about 50 further settings from the environment (`PLANT_*`, `PATIENT_INSULIN_GAIN*`,
  `DRAW_*`, `LEVEL_*`, `GE_SG`, `SLOW_SCALE`, `ANNOUNCE`). The reference values are the `PLANT_ENV` block at the top
  of `gen.py`; an arm changes them through its `env` hook, and each is documented where it was measured, in
  [ice/LESSONS.md](ice/LESSONS.md). The bundle's `plant/` is a **frozen copy** of
  `analysis/loopeval_analysis/ice_gen`, not this checkout's — that is what keeps older results reproducible, and it
  means a change to the checkout's plant code does not reach a run until the bundle is rebuilt.

## 3. Additive simulator

The reference is the code's defaults (the nr5 body, additive LESSONS 818) with `--enable rc_own`, so each twin gets
its donor's deployed RC mode. Templates default to
`~/.loop-eval/runs/2026-10-15-additive-templates/templates_pilot_resid_nr2.csv`.

```bash
cd analysis
python3 -m loopeval_analysis.patient_sim.cohort --n 12 --days 14 --seed0 1000 --enable rc_own \
  --controller loop-main --bin $B --out <fresh dir>/stock
python3 -m loopeval_analysis.patient_sim.cohort --n 12 --days 14 --seed0 1000 --enable rc_own \
  --controller loopalgorithm --flags-json gr2.json --bin $B --out <fresh dir>/gr2
```

- `--controller loop-main` is current Loop (class 1); `loopalgorithm` is class 2. A candidate is `--flags-json` with
  `{"*": [flag, …]}`, for example the gr2 list above.
- Numeric body settings go in `--set k=v`; `--enable` takes switch names only. Both reject a name the code does not
  read, with near matches, so a typo can no longer run as its own control. The switch list is
  [additive/MODEL_GUIDE.md](additive/MODEL_GUIDE.md); a run's own `cohort.json` records what it was given.
- Give `--bin` an immutable copy of the engine, the same one for an arm and its control.
- Use a fresh `--out` per arm (an existing directory returns cached people) and `--n` of 3 or more.
- Score paired per-twin deltas and lift over the insulin-needs dial with
  `python3 -m loopeval_analysis.patient_sim.candidates <baseline> <dial ×0.95> <dial ×1.05> <arm> …`, where the dial
  arms are the baseline with `{"*": ["--candidate-insulin-needs", "0.95"]}` and `1.05`. The first 2 days are dropped.
- If an arm's `truth.pkl` glucose is bit-identical to its control's, the flags never arrived.

## Cross-checking a candidate on all three

A candidate is the same set of engine flags in all three: the replay command line, the `flags` of a `gen.py` arm and
the `--flags-json` of an additive arm. Rank on ΔTIR and Δt<70, report t<54 beside them, and give no verdict where the
simulators disagree on the direction of t<70 ([FRONTIERS.md](FRONTIERS.md)).

**Before quoting a number from any of them**, read [OVERVIEW.md → Natural experiments](OVERVIEW.md) for which measure
answers which question. Three apply to every comparison here: the size of a TIR gain is a floor from all three tools
and has no measured scaling; a ratio of a predicted spread to a field spread is evidence of nothing; and every
low-range figure names the body that produced it.
