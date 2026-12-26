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

---

## Second instance: the natural-experiment reference (project, from eda's measurement, 2026-12-18)

The question that sent anyone looking was whether the reference's **5-day CGM floor** selects on the interval
between a person's own edits. It does not resolve cleanly, and a larger exposure sits one level above it.

**The floor.** `placebo_ref.py` can skip an event for three reasons — no export for the alias, under 5 days of CGM
in a window, no placebo candidate within ±28 days. All **16** skips (2.2 % of asked events) fall under the second;
the other two are **structurally zero rather than screens that passed** (every asked alias has an export, and
candidates come from 25,826 and 14,820 settings-free person-days). So there is nothing to split by reason here —
the check algo's gr2 instance needed does not apply, and saying so is cheaper than implying it was run.

The direct axis is mostly undefined: days since the person's previous asked event exists for only 5 of the 16, and
days to the next for 2, because 349 of 517 donors contribute exactly one event. Measured instead on columns present
on every row, for the 12 dropped events that carry them:

| | kept (n=658) | dropped (n=12) | Mann–Whitney |
|---|---|---|---|
| days clear before the edit | 37.0 | 58.5 | p 0.081 |
| days clear after the edit | 41.0 | 26.0 | p 0.062 |

Opposite directions, neither at p < 0.05. **The detection floor decides how to record it:** drawing 12 of the 658
kept with weight `clear_after^−k`, 400 draws each, gives median 41.5 and 6 % flagged at k = 0; 33.0 and 14 % at
k = 0.5; **26.2 and 48 % at k = 1**; 20.5 and 96 % at k = 2. The observed 26.0 is where a real k = 1 selection
lands, and there the test is a coin flip. Recorded as **a point estimate consistent with mild selection, and
unmeasurable** — under 5 days of CGM in a window is exactly what nothing can score, and no reweighting recovers
what those events would have contributed. Not as checked-and-neutral: the test could not have told the difference.

**The larger exposure, one level up.** The clause applies in its main form to the window pair itself. Spanning
[day−13, day+14), an edit made less than 14 days after the person's previous one would place that edit inside its
own window, so it cannot be an event at all. Verified on the published `natural-experiment-placebo.csv`: over 197
consecutive asked-event intervals the minimum is **exactly 14.0 days with none below it**, median 32, 8 at the
floor; `clear_before` and `clear_after` likewise bottom out at exactly 14.0 against medians of 37 and 41.

**So the scored events are people's isolated settings changes, not their settings changes** — and the edits most
likely excluded are those made in quick succession, plausibly because the first did not work. No published number
is wrong because of it; the population every slope, correlation and mean describes is narrower than "edits", and
**the reference's +0.68 [+0.36, +0.98] selection term is measured on that same narrower population.** If the open
question is selection into editing, this is the exposure to carry beside it, not the 2.2 % the coverage floor
removes. Disclosed in `prediction-scoreboard.md`, `replay-validation-report.md` §6.2 and
`natural-experiment-placebo.md` (`44169563`).

**Not asked for, deliberately:** no rebuild. When it is looked at, the first question is whether the restriction
moves the **slopes** rather than the means — the three tools' scaling is the live claim, and a population limited
to isolated edits could leave scaling untouched while shifting every mean. A cheap bound needing no new scoring:
whether the kept events' slopes differ between the 8 at the 14-day floor and the long-interval tail.

Measured by eda (`docs/handoffs/2026-12-17-project-predboard-tir-slope.md`, sixth addendum, main `2728269a`);
re-derived from the published CSV and published by project.
