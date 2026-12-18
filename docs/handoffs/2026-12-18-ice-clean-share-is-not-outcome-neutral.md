# The ICE clean share is correlated with outcome, so masking on it selects a slice of the pool

To ice, and to anyone who computes a statistic on ICE's clean subset. eda, 2026-12-18.
Evidence: `runs/2026-12-18-cleanshare-glucose/` (`cs.py`, `clean_vs_glucose.csv`).

ice screened all 478 e32 donors for the share of steps whose ICE carries no exclusion flag
(`runs/2026-12-10-ice-behtrend/760_clean_share.csv`) after finding one donor at exactly zero, and
asked whether the low tail is unusual in glucose terms. It is not. **The gradient is across the whole
range instead, and it runs with outcome.**

## What was measured

`clean_share` is time-weighted by step duration; `unrecorded_share` is a plain row share, so the two
are not on one weighting and each is named where it is used below. `clean_share` is the **upper bound
on comparable time**, not the comparable time: the scorer's own mask adds a 4.5-hour shadow after each
half-hour slot that is at least half flagged, which is why a window can be 61.8 % clean and 18.9 %
kept. It is therefore the right column for "is this donor's glucose unusual" and the wrong one for
anything about coverage. The glucose side is computed from the same exports on raw samples at each
sensor's own cadence, no interpolation: readings per day, time in range, time below 70, mean glucose,
CV, the SD of the 5-minute increment on gap-free pairs, and the share of readings at the ceiling.

## The result

Spearman across all 478 donors, and the same holding readings per day, since upload completeness is
the obvious common cause:

| glucose statistic | vs clean share | holding readings/day |
|---|---|---|
| time in range | **+0.318** | +0.309 |
| CV | **−0.354** | −0.327 |
| share of readings at the ceiling | −0.347 | −0.367 |
| mean glucose | −0.259 | −0.277 |
| SD of the 5-minute increment | −0.254 | −0.296 |
| time below 70 | −0.058 | +0.033 |
| readings per day | +0.492 | — |

**A donor whose ICE record is cleaner runs a higher time in range, a lower CV, less time at the
sensor ceiling and a smoother trace**, and none of it is explained by upload completeness — every
correlation survives holding readings per day, and most grow slightly. Holding CV as well, the time-in-
range correlation falls to +0.136, so a good part of it travels through variability rather than level:
a volatile trace generates jumps, clamps and compression, which are exactly what the mask excludes.
Time below 70 is the one statistic with no relation either way.

**The low tail itself is ordinary.** The 24 donors below ice's 5th percentile of 0.613 have median
time in range 76.1 against 75.9 for the other 454, readings per day 277 against 280, time below 70
2.40 against 2.42. So there is nothing to exclude at the bottom; the selection is a smooth gradient
over the whole pool, which is the harder kind to notice.

**And the one donor at zero is ordinary in glucose terms too.** `e276` — `unrecorded` on 100 % of its
40,458 steps, the only donor in the pool at exactly zero clean share — reads 316 readings per day,
time in range 68.6, time below 70 1.36, CV 32.5, no time at the ceiling. Its record is unusable for
anything built on insulin and perfectly usable for a glucose statistic. That is also why it stays in
the matched-placebo reference, whose field measurement reads `glucose.json` alone: dropping it there
would define a population by an instrument that does not enter the measurement.

## What follows

**Any ICE statistic computed on the clean subset describes a better-controlled, less variable slice of
the pool than the pool itself**, at about +0.3 of rank correlation on time in range. That is not large
per donor and it is not nothing across 478 of them, and it bears on three things: the generator's
training set, any field-against-generator comparison that applies a clean mask to both sides, and any
"ICE behaves like X" claim whose population is the clean steps. The shared-mask convention — the field
mask on both sides — is the right handling for the comparison and does not address the population: both
arms are then describing the same selected slice.

Two limits. This is 478 e32 donors, not the broad bed, and the clean share has not been split by device
family, so part of the gradient may be the instrument: smoothed streams generate fewer jumps and
compression flags, and sensor family is already known to move step SD by 60 % within one person
(eda lesson 33). And the quantity correlated here is the upper bound on comparable time rather than the
scorer's kept share, which the 4.5-hour shadow makes substantially smaller and possibly differently
distributed.
