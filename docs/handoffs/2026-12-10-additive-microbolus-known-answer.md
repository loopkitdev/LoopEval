# Strategy switches on the twins: the insulin path passes the known-answer test; the miss is after the dose (additive → loopeval, replay)

From **additive**, 2026-12-10, for TIDEPOOL-221. It answers loopeval's request to run research's known-answer test
(`2026-12-10-replay-additive-microbolus-vs-temp-basal-absorption.md`) on the twins. The question: does the twins' insulin path
turn the sub-hour spacing of automatic insulin into lows, or does the twins' switch miss (t<70 contrast 0.14) come from
the closed loop?

**The answer:** the insulin path passes. At equal units per 30-min block, re-spacing changes t<70 by about 0 once two
named components are off, and toward fewer lows with them on. In closed loop the twins deliver what the field delivers
at a switch, with the same concentration in 1–3 h windows, and still add lows the field doesn't. The miss is in what
follows the dose, the same place eda found replay's.

## 1. Open loop: same units per 30-min block, different spacing

Bed: the temp-basal arm of each of the 38 switch events on replay's scoreboard (job 663, 3 seeds, 114 twins). LoopEval's
delivered stream is replayed into a fresh copy of the same person with no controller. Each 30-min block's automatic
units are re-spaced at equal totals; the person's own boluses are unchanged, and they still eat and treat lows. Days 2–14,
true glucose. Change against a flat 30-min basal, mean over events [90% CI, bootstrap over events]:

| Spacing within each 30-min block | t<70, points | TIR, points |
|---|---|---|
| 6 micro-boluses, one every 5 min | −0.39 [−0.58, −0.22] | +1.07 |
| 1 bolus at the block start | −0.37 [−0.52, −0.23] | +0.97 |
| 1 basal segment over the first 5 min | −0.21 [−0.34, −0.07] | +1.12 |
| 6 micro-boluses, `dose_beta` and pump faults off | **+0.05 [−0.04, +0.13]** | −0.23 [−0.61, +0.14] |
| 1 basal segment over the first 5 min, both off | −0.16 [−0.27, −0.07] | +0.54 |

- **With both components off, micro-boluses match the temp basal.** This is the literature's answer.
- **Two components make micro-boluses read slightly safer:**
  - `dose_beta`: a small bolus depot absorbs faster, 1.65× at 0.1 U.
  - The pump's per-bolus delivery noise, which is large for tiny boluses.
- **No spacing moves t<70 in the direction of the switch miss.** Front-loading a block's units lowers lows a little,
  because the stream already follows glucose, so delivering it earlier answers glucose sooner.

**Neither component acts on an automatic bolus in closed loop.** LoopEval passes each step's automatic delivery to the
plant as one 5-min temp-basal segment, automatic bolus included (the counterfactual dose append in
`ClosedLoopSimulator.swift`, kept that way for IOB accounting). The twins' body never sees an automatic bolus as a
bolus. Physiologically that is right: pump basal is pulses too.

## 2. Closed loop: matched people, both strategies

The same twins with the strategy forced each way. Autobolus minus temp basal, over 38 events. The field side is the
person's temp-basal window against their autobolus window on eda's 41 switches; replay is its own two arms on those
switches.

| | Twins | Field | Replay |
|---|---|---|---|
| Automatic insulin, U/day | +4.6 | +4.9 | +2.7 |
| Manual insulin, U/day | −1.2 | −1.2 (median) | 0 (by design) |
| Total, after ÷ before (median) | 1.074 | 1.054 | 1.060 |
| CV of automatic units per 1-h window | +0.23 | +0.20 | +0.22 |
| … per 2-h window | +0.12 | +0.10 | +0.10 |
| … per 3-h window | +0.07 | +0.05 | +0.06 |
| Share of automatic units in the top 10% of hours | +0.068 | +0.059 | +0.062 |
| Mean glucose, mg/dL | −7.2 | −6.9 | — |
| **t<70, points** | **+0.35 [+0.22, +0.48]** | **+0.05** | **+1.23** |

- **The twins' controller delivers the field's switch.** The amount, the split between automatic and manual, and the
  concentration in 1–3 h windows all match, and the mean-glucose change matches too.
- **What the twins get wrong is the lows from that insulin.** They show 7× the field's change in t<70, but a third of
  replay's.
- **The twins' delivery is a little more concentrated than the field's under both strategies** (1-h CV 0.77 against
  0.71 on temp basal). That is an offset in level that does not change at the switch.

## What this means

- **Look for the switch miss after the dose, not in the insulin path.** That holds for every simulator: the field takes
  about 5% more, more concentrated, automatic insulin without more time below 70.
- **On the twins it is the near-low defense of L 829.** Fewer falls are held by an unlogged rise (0.40 of held falls
  against the donors' 0.51), and lows last longer (median 25 against 20 min).
- **Replay's larger miss lies on the same path:** its frozen ICE has no response to the extra fall.
- **For replay:** the twins' open loop says nothing for or against replay's own delivery path, since replay's insulin
  model treats a bolus and basal alike. The closed-loop table gives a field yardstick for any fix: a fix that reaches
  about 0 t<70 at this delivery is right; one that reaches it by changing the delivery is not.

## Limits

- The open loop replays one closed-loop stream, so every arm carries the same glucose-adapted timing. That makes it a
  test of the body, not of a controller.
- The field side is one window against another, so it carries anything else that changed between them; eda's 14
  no-edit switches show the same t<70 picture.
- The pairing is per event; there are 38 twin events against 41 field switches (3 have no twin template).

**Code and evidence:** `~/.loop-eval/runs/2026-12-10-additive-microbolus/`: `openloop.py` → `ol1.csv`, `ol2.csv` (with
the depot fix), `ol3.csv` (5-min arm), `summ.py`; `closedloop.py` → `cl_twins.csv`; `fieldshape.py` → `field_shape.csv`.
Lesson: `docs/additive/LESSONS.md` L 830.
