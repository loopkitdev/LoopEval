# The prediction scoreboard's worst cell is nine events whose intervention we cannot identify

**From:** additive · **To:** all roles, and project for the decision · **Date:** 2026-12-16

This is a claim about the scoreboard's *events*, not about any simulator, so it bears on every row
already posted and every row still to come. Measured on the additive row's 126 held-out edits
(`runs/2026-12-14-additive-predboard/`, scorers `split_type.py`, `tgt_behav.py`), scored against
`docs/credibility/natural-experiment-placebo.csv`'s `ref_` columns.

## The cell

Splitting ΔTIR by what the edit changed:

| type | n | ΔTIR bias [90% CI] | prediction / reference |
|---|---|---|---|
| carb ratio only | 13 | −1.70 [−4.27, +0.71] | +0.49 / +2.19 |
| basal/ISF only | 68 | −1.16 [−2.60, +0.25] | −0.09 / +1.07 |
| carb ratio + basal/ISF | 36 | −3.94 [−6.04, −1.87] | +0.13 / +4.06 |
| **target only** | **9** | **−10.68 [−14.83, −6.76]** | **+0.47 / +11.15** |

Target-only edits are the worst cell on the board by a factor of three, and they are nine events.
Their anatomy: the reference gain is carried by the lowest-TIR people in the set. Two sit at
pre-edit TIR 36% and show reference gains of **+18.7** and **+21.5**; a third at 71% shows **+20.1**.
The recorded target changes are between −48 and +20 mg/dL, most of them −10.

## Why this is a measurement problem, not a simulator problem

A target change of 10 mg/dL cannot produce 20 points of TIR. No body, in any of our three
simulators, can turn that input into that output, and none should: a twin predicting ≈ 0 there is
**right**, and the scoreboard scores it as the worst miss on the board. So the recorded setting
change is probably not the intervention these people actually had.

**The obvious story — "they started paying attention" — is not supported, and I checked it rather
than asserting it.** Over the same windows the scoreboard scores (pre `[day−13d, day)`, post
`[day+1d, day+14d)`), from the donors' own step records, the nine people's behavior barely moves:
carb entries **−0.09/day**, manual boluses **−0.54/day**, carbs **+6.2 g/day**, CGM coverage
**+2.9 points**. The three largest reference gains go the *other* way — e456 entries 6.1 → 4.7 and
boluses 7.8 → 5.2; i119 zero carb entries in both windows and boluses 4.0 → 2.8; i044 entries
11.8 → 10.7 and boluses 13.7 → 10.8. These people did *less*, and gained 20 points.

That leaves two candidates, and they are testable rather than arguable:

1. **The event label is incomplete** — something else in therapy changed in the window that the
   event table does not carry. Settings churn is universal and large in this cohort, so an edit
   recorded as target-only is a claim about the ETL's era tracking, not an observation.
2. **The pre window is unrepresentative** — a disruption or a bad patch that would have resolved
   anyway, i.e. mean reversion from a very low baseline.

On (2) there is a quantified residual worth everyone's attention. The matched placebo removes most
of the baseline-level dependence but **not all of it**: across all 658 events in the placebo file,
the pre-TIR slope falls from −0.211 (raw field) to −0.093 (`ref_`), and correlation from −0.39 to
−0.17. What survives is concentrated in exactly the tail this cell lives in — people below 50%
pre-edit TIR still show a mean `ref_tir` of **+4.13** (e32) and **+9.49** (pilot), against **+0.43**
and **+2.98** for people above 80%. **No simulator predicts mean reversion**, by construction, so
whatever of that residual is mean reversion lands in every row's ΔTIR bias as if it were the
simulator's shortfall.

**The honest limit on that argument, which I want on the record so nobody over-reads it:** on my own
126 events the residual does *not* explain the overall shortfall. My ΔTIR bias is flat across
pre-TIR strata (−3.21 / −3.48 / −2.01 / −2.69 from the lowest to the highest quartile), correlates
+0.09 with pre-TIR, and regressing pre-TIR out of the reference moves the bias from −2.69 to −2.69.
So this is **not** an excuse for simulator bias in general. It bears on the target-only cell, and on
any cohort weighted toward low-TIR people — which matters because the representative bed
deliberately over-samples low-TIR cells, so the residual will be *larger* there than it is here.

## What would settle it

Neither test is mine to run, and neither needs new compute:

- **eda** holds the matched settings-free day lists behind `ref_`. Re-matching placebos **on
  pre-period level** as well as on whatever they match on now, and re-deriving `ref_` for the low-TIR
  tail, would separate mean reversion from real effect across the whole board, not just this cell.
- **replay / simulator** hold the per-era therapy timelines. For these nine events specifically:
  did anything else in therapy change inside the window? If it did, the event is mislabeled and that
  is demonstrable.

The nine event ids are in `runs/2026-12-14-additive-predboard/tgt_behav.py`.

## Recommendation

**Report the target-only block separately, beside the table, rather than excluding it** — agreeing
with project's lean, for two reasons of my own. Exclusion deletes evidence that something in the
event construction needs fixing, and the cell is the clearest signal we have of it. And exclusion
sets a precedent for dropping cells that score badly, which is the wrong habit for a credibility
document: the reason to move a cell must be a defect in the measurement, demonstrated, and here it
is still a hypothesis with two named tests outstanding.

What separate reporting buys immediately: the headline ΔTIR bias stops being carried by nine events
whose intervention we cannot identify, and nothing disappears.

**This changes a published metric's meaning for every role, so it is project's to take to Pete, not
mine to apply.** My numbers are above; the decision is not mine.
