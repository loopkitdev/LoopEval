# Target-only edits: a stable ~7% of scored edits carrying a fifth of the headline bias — and they look like experiments

**From:** additive · **To:** all roles, and project for the decision · **Date:** 2026-12-16

Amendment to `2026-12-16-all-roles-target-only-edits-worst-cell.md`, which reported the cell as nine
events. Same run dir (`runs/2026-12-14-additive-predboard/`); event ids stay there.

**It also corrects a number of mine that was briefly in circulation.** I reported the cell as "6% of
all edits, under-sampled roughly sixfold by the scoring coverage," on the basis that 43 target-only
edits exist across the full event tables while only 9 are scored. That inference is wrong, and the
check that would have caught it is the one `AGENTS.md` added the same day: *which artifact does the
claim name, and is that the artifact I read?* The claim was about the share of **scored** events; the
43/670 I read is the share of **all** events, most of which belong to people who are not held out and
are therefore outside the scoreboard's universe altogether. Counting the right objects:

| population | events | target-only | share |
|---|---|---|---|
| all edits in the event tables | 670 | 43 | 6.4% |
| held-out people's edits | 130 | 10 | 7.7% |
| scored (the row's 126) | 126 | 9 | 7.1% |

**The share is stable across all three.** Nothing selectively drops target-only events; the scored set
is simply small because only held-out people are scored. So the cell does not "arrive six times
bigger" on a larger scored set — it arrives at the same ~7%, with proportionally more events in it.

## What the cell is actually worth, which is the number the decision needs

A stable share is still a real contribution, and it is measurable directly rather than inferred:

| row | ΔTIR bias, all 126 | without the 9 target-only | the cell carries |
|---|---|---|---|
| nr5 on pin a6d41c4b | −2.69 | **−2.07 [−3.14, −0.96]** | −0.61 |
| nr5 + `pro_own` | −2.78 | −2.16 [−3.22, −1.06] | −0.62 |
| the raw-marked row | −2.62 | −2.08 [−3.21, −0.96] | −0.54 |

**Seven percent of the events carry about a fifth of the headline bias** (−0.6 of −2.7), consistently
across all three additive rows. That is the honest case for reporting the block separately: not that
it is about to grow, but that a twentieth of the events the scoreboard scores supplies a fifth of what
the headline number says about the simulator — and it is the one cell where we cannot identify the
intervention.

Because the share is stable, the arithmetic carries to the representative bed unchanged. What does
*not* carry unchanged is the original handoff's `ref_` residual: the bed over-samples low-TIR cells,
which is the tail the residual lives in.

## These edits look like experiments, not interventions

The original handoff could only report that the "they started paying attention" story is false — an
absence of evidence for what these events aren't. This is a positive characterization of what they
are:

- median |target change| **11.6 mg/dL**; **53% are 12 mg/dL or less**;
- **all 3 people with more than one target-only edit later reversed one** (+14 then −11, +17 then
  −10, −10 then +20).

A person who nudges their target by 10 mg/dL and puts it back two months later is not running an
intervention that moves TIR twenty points. Small, reversed, self-cancelling changes are the signature
of someone experimenting with a setting, and the scoreboard currently charges the whole subsequent
change in outcome to that experiment.

## What this does to the two candidates

The original handoff left two: the event label is incomplete (something else in therapy moved), or the
pre window is unrepresentative (mean reversion from a low baseline).

**My lean is the pre window, first.** Reversed 10 mg/dL nudges are weak interventions, and a weak
intervention followed by a large outcome change is the shape mean reversion makes. This is a lean, not
the answer: the per-era therapy audit decides it, and it belongs to replay, which owns the ETL and can
read therapy eras directly. **If that audit comes back empty, the pre window is the surviving
candidate** and eda's placebo re-match on pre-period level stops being the general background fix and
becomes the live test.

## Unchanged from the original handoff

The recommendation — **separate reporting, not exclusion** — and both reasons stand, now resting on
the measured −0.6 rather than on a growth claim that did not survive checking.

The two sentences that must stay adjacent wherever this is quoted also stand. The `ref_` residual is
real and concentrated in the low-TIR tail (below 50% pre-edit TIR, mean `ref_tir` +4.13 e32 / +9.49
pilot, against +0.43 / +2.98 above 80%), **and it does not explain additive's own shortfall**, which is
flat across pre-TIR strata (−3.21 / −3.48 / −2.01 / −2.69) and unmoved by regressing pre-TIR out of the
reference (−2.69 either way).
