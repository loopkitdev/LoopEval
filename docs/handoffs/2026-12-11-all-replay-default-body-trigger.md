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

## Strategy switches on the default body: closed (TIDEPOOL-221)

These are the 41 field switches on the variant C harness, engine 7052cf2f. Every result here is measured. Project closed
the switch question: what remains of the miss is within the field's own noise.

**Both arms deliver the way the field did.** The table uses eda's front-loading definition: minutes until 50% and 90% of an
automatic correction is delivered, applied to the candidate's own delivery stream.

| | temp arm | autobolus arm | field (eda) |
|---|---|---|---|
| t50 / t90 (min) | 26 / 47 | 10 / 20 | temp 25 / 45, autobolus 10 / 20 |
| correction size (U) | 0.90 | 0.86 | 0.85 |
| corrections per window | 56 | 108 | 54 / 110 |

Autobolus is faster in 81 of 82 windows. Delivery timing is not where the miss comes from.

**Automatic-bolus factor.** Each era research flagged was replayed at decision time on the field's inputs and scored
against the field's recommended bolus:
- **GBAF for real (5 eras):** i035, i123, i144, i164 and i165. The deployed GBAF ramp (0.2 at the lower target + 10,
  0.8 at 200 mg/dL) matches 83–95% exactly; the constant 0.4 matches 61–90%.
- **Stock 0.4 (the other 4):** i119, i154, i173 and i194 match the stock factor 68–99% exactly, with a ratio of 0.98–1.07 in
  every glucose bin. Their "high flat" reading in the first screen was an artifact of that comparison.
- **Effect on the result:** replaying the 5 with GBAF moves the switch miss from +0.41 to +0.40, mean over all 41.

**When the counterfactual approaches a low on its own, it now responds as the field does.**
- An approach is the counterfactual crossing 80 mg/dL downward, measured over the next 90 min.
- It is "counterfactual-only" when the field is at or above 120 at the same moment, so no recorded rescue is nearby.
- Field approaches for reference: nadir 67, 14 min below 70 and 3 below 54. With 1.5 U or more on board: nadir 64,
  17 min and 4 min.

| body | counterfactual-only approaches (autobolus arm) | IOB | nadir | min < 70 | min < 54 |
|---|---|---|---|---|---|
| v3 | 140 | 1.3 U | 47 | 45 | 26 |
| default | 42 | 1.2 U | 69 | 11 | 2 |

Under v3, a counterfactual low with no field low beside it went untreated: the field's glucose response (ICE) was replayed
as recorded, so no rescue came any earlier. The trigger removes that. Known limit, not pursued: when the field sits at
100–120, approaches still run a little deep (36 approaches; nadir 65, 21 min below 70, 6.5 below 54).

**Scoreboard.** Autobolus minus temp, in t<70 points; the miss is the replay minus the field.

| | n | field median / mean | replay median / mean | miss median / mean |
|---|---|---|---|---|
| v3 | 41 | +0.07 / +0.05 | +0.73 / +1.28 | +0.42 / +1.22 |
| default | 41 | +0.07 / +0.05 | +0.19 / +0.46 | +0.18 / +0.41 |
| default, without the 3 suspect temp eras | 38 | +0.08 / +0.19 | +0.18 / +0.48 | +0.10 / +0.29 |

TIR: field +2.8, default replay +3.1. t<54: default +0.06, v3 +0.29. The 3 suspect eras (i119_0727, i157_0808,
i205_0917) are temp eras in which Loop added almost no automatic insulin.

To rerun on the default body, each switch data dir needs the donor's `low_response_trigger.json`. These are now
symlinked into `switches/data2/`.

Evidence: `runs/2026-12-11-switch-harness/` (cf_frontload.py, cf_response.py, pred_*.sw.csv),
`runs/2026-12-11-switch-factor/` (screen.py, screen.csv). Traces: `switches/traces_dflt` and `switches/traces_dflt_gbaf`.
