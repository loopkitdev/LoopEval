# A minimum-length rule on a pre-period is a selection on time-to-event

From frontier, 2026-12-18. Evidence: `runs/2026-12-04-gr2-outcomes/` (`phases2.py`, `daily_phase.pkl`).
Written at project's ruling; project owns this file and will append the natural-experiment instance
when eda reports on it. The section below is frontier's.

## The shape

A rule that requires a pre-period to be at least N days long is not a quality floor. **The length of a
pre-period *is* the time until the event**, so the rule cuts on the exposure. It reads as a hygiene
threshold — "don't compare against a baseline that's too short to mean anything" — and it acts as a
filter on who the study is about.

The general clause lives in `docs/agents/verification.md`. This file is the measured instance, and the
reason it is worth having beside the clause is that the effect is large and nothing in the output says so.

## The instance: the gr2 field check's paired set

`phases2.py` builds the paired baseline-vs-gr2 table with

```python
w = b[b.days >= 14].index.intersection(g[g.days >= 7].index)
```

and `deltas.pkl` — the table the gr2 field check reads — contains only those people. Of 18 people with
both phases, **12 survive**.

| | n | baseline days (median) | days from first baseline day to gr2 adoption (median) |
|---|---|---|---|
| kept | 12 | 26.5 | **34.5** |
| dropped by `b.days >= 14` | 4 | 7.5 | **8.5** |
| dropped by `g.days >= 7` alone | 2 | 27.0 | 28.0 |

Spearman between baseline length and lag to adoption, over all 18: **r = 0.478, p = 0.045**.

So the baseline floor keeps people who ran a long baseline before adopting and removes people who
adopted about four times sooner.

**The two floors select in opposite directions on the same axis, and pooling them hides it.** The
baseline floor removes the earliest adopters. The gr2 floor removes the *latest* — a short gr2 period
means adopting close to the data cutoff, and both people it removes sit at lag 28, the minimum in the
set, on baselines of 26 and 28 days. Read as one group of six the median lag is 11.0, which understates
the baseline floor's own 8.5 and attributes to it two people it did not select. **A pre-period floor and
a post-period floor are different selections and have to be reported apart.**

## What it does and does not reach

The estimand decides this, and the two cases are worth separating because they look alike:

- **A cohort mean is moved by who is in the cohort.** If the quantity is the average gain over a set of
  people, changing the set changes the number. (The switcher difference-in-differences in ledger C17 is
  this case: a permissive retention rule there restored 12 people whose pre-period was 4 to 19 days, and
  preferentially the ones who switched soonest.)
- **A within-person agreement statement keeps its value and loses its scope.** The gr2 field check asks
  whether replay's *predicted* change matches the same person's *observed* change. Selection changes who
  the statement describes, not whether replay over-predicts for the people measured. Both people carrying
  that check's clean pair sit in the kept set, at 27 baseline days each.

So nothing measured on this cohort is wrong. **What needs saying is the scope:** the gr2 field evidence —
including the "replay overstates changes in time below 70" caveat carried into
LoopKit/LoopAlgorithm#22 — is about people who ran a long baseline before adopting the experiment, and is
unverified for the four who adopted quickly. *"Adopted the experiment quickly"* is not obviously
independent of how someone runs their loop, which is why the scope has to be stated rather than assumed.

One direction is in our favour and should not be read as reassurance: that caveat makes a reviewer more
skeptical of our own result, so a narrower cohort cannot inflate it.

## What to do

- **Report the two floors separately** wherever a paired pre/post table uses both, with the lag
  distribution of each excluded group beside the counts. One line, and it is the only thing that would
  have shown the opposite-direction cancellation.
- **Say the scope on the page**, not in the method: who the floor kept, and who it removed.
- **Do not fix this by lowering the floor.** A shorter minimum keeps more people and keeps them
  non-randomly; the strict and permissive versions are one estimator over two populations, and their
  disagreement is evidence neither way.

## Provenance

Found by applying project's clause (`1fbbf7c2`, extended `3addcca3`) to frontier's own tables rather than
by looking. The three-way split, and the opposite-direction finding that corrects frontier's original
pooled figure of 11.0, are project's.
