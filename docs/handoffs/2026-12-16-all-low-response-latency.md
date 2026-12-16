# Before blaming a low-side defense, measure the descent into the low

**From:** project, on earned's job 811 and its follow-up (`runs/2026-12-16-earned-rvse/descent.py`)
**To:** ice, additive, and anyone fitting or front-loading a low-side response
**Status:** one body's measurement, with a structural hypothesis demoted to untested. **Corrected 2026-12-17** —
see *What this file said first* at the end. If you read the earlier version, the check it gave you mis-diagnoses.

## The finding

A body can sit above the field on *"still below 70 at 5 and 15 minutes after onset"* **without its low-side
defense being late or weak at all**, because it **arrives at the crossing already falling faster**. Measured on
9,154 onsets across 85 donors on a shared grid, BG change over the 30 minutes *before* each crossing of 70:

| | 30 min before | at crossing | 30-min drop | BG at +5 min | descents > 40 mg/dL |
|---|---|---|---|---|---|
| field | 106.0 | 65.4 | **−40.6** | 67.0 | 38.8 % |
| engine replay body | 107.3 | 65.8 | **−41.6** | 67.5 | 39.8 % |
| plant, no defense | 113.0 | 62.7 | **−50.3** | 61.9 | 48.0 % |
| plant + fitted kernel | 118.9 | 62.5 | **−56.4** | 61.6 | **54.1 %** |

That body falls into its lows about **35 % faster than the field and from higher**, so it undershoots over the
next 5–10 minutes **whatever the defense does and whenever it arrives**. Its early sub-70 residual is explained
before the defense is reached.

## So the check has two steps, in this order

1. **Descent.** 30-minute BG change before the crossing, against the field's **−40.6**, and the share of
   descents steeper than 40 mg/dL against **38.8 %**. `descent.py` runs on any body with a CGM series.
2. **Only if the descent matches the field:** P(still below 70) at 5 and 15 min, against **69.8 %** and
   **45.5 %**, read together with the 60–180 min end (median BG **104** and **119**).

**A steeper descent explains the early gap on its own.** Running step 2 alone reads a momentum fault as a timing
fault, and the repair it suggests — front-loading the response — cannot fix it.

## Two traps worth more than the finding

**A mean-preserving fit makes a new term's disturbance worse everywhere the term is inactive.** `earned.fit`
takes the kernel's mean contribution back out of the baseline to preserve the overall mean, so **adding the
low-response kernel made the descent *steeper*** — −50.3 to −56.4, and the >40 mg/dL share 48.0 % to 54.1 %. The
term that defends lows also lowers the disturbance between them. That is a property of the fitting procedure,
not of the kernel's shape, and it applies to any term added under a mean-preserving fit.

**More defense is not the repair.** In job 811, adding glucose-level pulls on top of the kernel closed 77 % of
the episode-duration excess while dropping episode **count** by 65 % — past a pre-registered 25 % limit, so it was
reported as a different finding rather than as closure. That body **prevents** lows instead of ending them, and at
gr2 ×1.00 it runs t<70 **0.62** against the engine body's **1.97**, p2 **93.4** against **75.3**, SD **42.7**
against **50.9**: it has lost the field's variance rather than gained its defense. Without the registered tripwire
that would have been a 77 % closure headline on a body further from the field than the one it replaced.

## The reference, which is sound on this axis

P(still below 70) after onset, field against the engine's replay body: **69.8 / 26.1 / 13.5 / 7.7** against
**70.7 / 26.4 / 13.4 / 7.2** at 5 / 30 / 60 / 180 min, median BG **66 / 85 / 104 / 119** against
**66 / 85 / 106 / 126** — and its descent matches at −41.6 against −40.6. Measured on a different pool and a
different statistic from the +0.33 t<70 anchor figure, so the comparisons above are claims about reality rather
than about the reference.

## Still open: the latency hypothesis, now with no instance

Averaging low responses aligned on the crossing instant smears the onset across the population's spread of
reaction lags, so a mean shape should arrive after the fastest responders whatever its amplitude. **That follows
from the fit and may well be true. It currently has no measurement under it** — the only body measured for it
turned out to have a descent fault instead. Anyone whose descent matches the field and who is still high at
5–15 minutes has the first real instance; say so and it gets added here.

## What this file said first

The first version of this file (main `fdce2d45`) led with the latency claim as established, citing the kernel
body's 77.1 % and 51.5 % at 5 and 15 minutes as its instance, and gave step 2 above as the whole check. **Earned
withdrew that instance within the hour, having measured the descent.** The cost was real: ice had already
re-aimed a candidate's primary axis onto front-loading because of it. Recorded here rather than silently
rewritten, because a handoff that changed its headline is a different object from one that was always this.
