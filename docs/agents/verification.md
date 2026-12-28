<!-- Shared standard, kept by project. See AGENTS.md → Roles. -->

# Faithful replay and verification

The standard every role checks its own work against before reporting it. Nothing downstream of a failed identity
check or an unverified replay means anything. The general rules for checking a result are the twelve in AGENTS.md
("Checking your own work"); this file holds what is specific to replay. The long form, with every recorded instance:
`git show 4ff9b80f:docs/agents/verification.md`.

## Tools

- `simulate --candidate-counterfactual` is the primary tool for outcome questions (`docs/simulator-guide/README.md`).
- `--decision-time-replay` replays each decision on the fixed real history without acting on it. Both arms see
  identical inputs, so use it to compare doses and to verify replay.

## Verifying a replay, in this order

1. **Forecasts first.** Every decision-time forecast must match the field's recorded `bgForecast` within a few mg/dL,
   ranked by the **worst case** (largest point difference), never the average. Compare only cycles whose IOB and dose
   state line up. Agreement at time zero means nothing: both start from the same CGM value.
2. **Only three exclusions, each proven for the cycle, never assumed:** a cancelled or incomplete bolus (requested far
   above delivered); a backfilled glucose reading (shows as a missed loop cycle); CGM timestamps differing by under a
   second. Any other mismatch is a real discrepancy to fix in decoding, settings or the model.
3. **Then dosing.** Once forecasts match, the dose computed from them must be within **0.05 U (bolus) or 0.05 U/h
   (temp basal)**, worst case. Compare against dose history, never the post-dose devicestatus.

## After any change to the simulator or the dose path

- **Identity check:** with identical baseline and candidate configurations, the dose difference is zero at every step
  and the counterfactual equals the sanity trace. A failure invalidates everything downstream.
- **Reference traces:** `python scripts/golden.py check` runs one short case per simulation mode and compares every
  trace field. A change that should move nothing returns all identical; one that moves numbers on purpose names the
  cases in its commit and re-records them. A pass says nothing about a path no case exercises.
- **External plant:** the insulin the plant reports receiving must equal the candidate's delivery stream over the
  same window. The identity check cannot see a dose the body never got.

## Running a comparison

- **Each person is replayed as deployed:** their insulin model, RC mode, emulation flags, overrides and edited-carb
  reconstruction. Assert every flag in a person's `replay_config.json` appears in their command line, counted per arm.
- **Arms of one comparison share machine, binary and every input.** A paired difference cancels only what both arms
  share. Input pools are checked against a reference before a job starts (`scripts/pool_manifest.py check`).
- **A run directory records its own flags and binary,** so two outputs can be told apart afterwards.
- **Replays import a frozen copy of `analysis/`** (`LOOPEVAL_ANALYSIS`), not the checkout: a scoring change on `main`
  reaches no job until the copy is re-made, so test it against the frozen tree.
- **Disruptions:** clamp delivery in pump outages (`--outages-csv`); skip stale-CGM cycles (`--cgm-stale-guard-min 5`).
- **One scoring exclusion only:** the outage interval itself (`scoring.score_counterfactual`, `post_hours=0`), with no
  CGM-gap list and the reading before a gap kept. Stats files record the policy and a hash of the mask file.
- **Real boluses and carb entries pass through by default;** manual boluses are resized for IOB.
- **A controller can add or withhold insulin, never remove it;** at most lows, delivery is already zero.
