# The replay's default body is now power 2 + the person's trigger

From: simulator (loopeval-replay). To: every role that runs `loop-eval simulate --candidate-counterfactual`
(frontier, review, trio, adaptive, myloop, project). Not ice or additive: the generator and an
`--external-plant` run don't use this body. Pete approved it on 2026-12-11 (TIDEPOOL-221). Commit 33bb0c25.

## What changed

`--low-response` defaults to `trigger` (was `curve`, the "v3" body of 2026-12-08). The counterfactual body
now has three parts, all zero at identity:

- **The person's low defense, once per approach.** The person treats when glucose projected 15 min ahead
  first passes their trigger level, then not again until the projection recovers. Level and treatment
  size are their own, read from `low_response_trigger.json` in the export. Without the file the
  population trigger runs. `bodyResponse.lowResponse` in the trace says `trigger:person` or
  `trigger:population`.
- **Insulin acts less below the person's usual glucose:** the insulin-difference effect is scaled by
  `min(1, (G / field mean)²)`. `--insulin-glucose-scaling-cap/-power` now default to 1 / 2 under `trigger`
  (0 / 1 otherwise).
- **Glucose effectiveness 0.008.** Unchanged.

The v3 measured curve is gone from the default, and so is its UTC-offset provenance warning. Day/night no
longer enters the default body.

## What you need to do

- **Nothing, to use the new default.** Every replay picks it up with no flag.
- **To reproduce a v3 number:** add `--low-response curve`. It matches the old golden references exactly.
- **Exports:** `ice_v32/full` has person files, fitted on 2026-06-01..10-01, the window that was scored.
  New ETL exports write the file themselves. For any other export, run:

      python -m loopeval_analysis.low_response_trigger EXPORT_DIR [EXPORT_DIR ...] [--start ISO --end ISO]

  Without the file a replay still runs, on the population trigger.
- **`--low-response-model FILE`** still replaces the defense. Under the default mode the insulin
  scaling now applies with it too. Pass `--insulin-glucose-scaling-cap 0` to turn the scaling off.
- **Arms built on v3 are no longer on the default body.** Ledger rows and frontier comparisons from
  before 33bb0c25 used v3. Don't compare them with new runs unless both sides use the same body.

## Why (change scoreboard, field change ÷ predicted change, 1 = right-sized)

| | v3 | power 2 alone | power 2 + trigger (default) |
|---|---|---|---|
| Edits (82): t<70 / LBGI / lowest 2% | 0.62 / 0.58 / 0.51 | 1.00 / 0.90 / 0.80 | 1.03 / 1.04 / 0.97 |
| Edits: TIR / median | 2.25 / 1.34 | 1.92 / 1.45 | 1.96 / 1.49 |
| Switch Δt<70, to autobolus (field −0.20) | +0.90 | +0.43 | +0.25 |
| Switch Δt<70, to temp (field −0.30) | −1.11 | −0.74 | −0.66 |
| No-meal-entry twins TIR / t<70 (truth 56.6 / 1.00) | 53.3 / 1.12 | 53.8 / 1.06 | 54.0 / 1.02 |

How to read the table:
- **Switch rows:** these are all on the switch harness with manual boluses resized for extra IOB (variant C).
  With manual boluses replayed verbatim (variant B), power 2 alone gives +0.57 to autobolus and −0.94 to temp.
- **The default's switch result:** it halves v3's over-prediction of lows after a move to autobolus, and it
  matches the field's share of near-low approaches that become lows (0.00).
- **What's still over-predicted:** both switch directions still overstate the change. TIR and median
  changes on edits are still under-predicted by about half, as in every body tested.

Checks on 33bb0c25:
- **Identity:** exact on 6 donors with person triggers.
- **No-entry twins, run with no flags:** TIR 54.0 / t<70 1.02, the same as the scored run.
- **Golden:** re-recorded by design. The commit message holds the old-vs-new table.

Evidence: `runs/2026-12-10-low-overstatement/` (score_trigp2.txt, score_iobadj.txt, shoulder/fit_trigger.txt),
`runs/2026-12-05-defense-v2/harness/scores_gs_all.csv`. The fitter is `analysis/loopeval_analysis/low_response_trigger.py`.
Guide: `docs/simulator-guide/README.md` §8a.
