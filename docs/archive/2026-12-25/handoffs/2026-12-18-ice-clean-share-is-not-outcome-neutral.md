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
per donor and it is not nothing across 478 of them. It bears on any field-against-generator comparison
that applies a clean mask to both sides, and on any "ICE behaves like X" claim whose population is the
clean steps: the shared-mask convention — the field's mask on both arms — is the right handling for the
*comparison* and does not address the *population*, since both arms then describe the same selected
slice.

**It does not, however, select the training population, and the addendum below measures how little it
does.** An earlier version of this paragraph said the gradient reaches "the generator's training set",
which invites the wrong picture. ice checked the loader rather than recalling it: no donor is excluded,
every row is carried through unclean periods with a validity flag, and all 478 donors contribute. What
the flag selects is the ICE *target*, per step — the loss is masked where ICE is NaN — so the model
learns ICE from the cleaner parts of each person's record and is then asked to generate everywhere.
That exposure is **within** a donor. The only between-donor component is a soft one: the loss is
weighted by each donor's clean step count, so a donor at 0.61 clean contributes about two-thirds the
targets of one at 0.90.

Two limits. This is 478 e32 donors, not the broad bed, and the clean share has not been split by device
family, so part of the gradient may be the instrument: smoothed streams generate fewer jumps and
compression flags, and sensor family is already known to move step SD by 60 % within one person
(eda lesson 33). And the quantity correlated here is the upper bound on comparable time rather than the
scorer's kept share, which the 4.5-hour shadow makes substantially smaller and possibly differently
distributed.


## Addendum: how much the loss weighting shifts the donor population

ice asked for the diagnostic that separates its three exposures — exclusion (none), the per-step ICE
target (within-donor), and the loss being weighted by each donor's clean step count (between-donor).
Weighting each donor by its estimated clean step count and comparing the weighted mean against the
plain mean over the 478:

| | unweighted | loss-weighted | shift (95 % interval over donors) |
|---|---|---|---|
| time in range | 74.37 | 74.74 | **+0.37 [+0.16, +0.58]** |
| CV | 35.04 | 34.87 | −0.18 [−0.26, −0.09] |
| mean glucose | 145.92 | 145.38 | −0.55 [−0.95, −0.15] |
| readings per day | 281.46 | 283.95 | +2.49 [+1.88, +3.17] |
| SD of the 5-minute increment | 7.25 | 7.22 | −0.03 [−0.06, −0.00] |
| time below 70 | 3.02 | 2.99 | −0.03 [−0.07, +0.02] |

**So the between-donor component is real and small: about four tenths of a point of time in range.**
Weighting by the row count alone, with no cleanliness in it, gives +0.06, so the cleanliness weighting
contributes about +0.31 of the +0.37. Dropping the one zero-clean donor moves the pool mean by 0.012.
Time below 70 does not shift clear of zero, which matters for reading the generator's low-side gap.

**The answer to the question behind the diagnostic is therefore that the exposure is the per-step
target, not the population.** A third of a time-in-range point across 478 donors is not what would make
a generator's disturbance mean 2.9 mg/dL/h short. Where in a person's record the model learns ICE — the
calmer stretches of it, since a volatile trace generates the flags that remove the target — is a
different problem from population selection and the one worth the effort.

One limit on the weight: the file carries a duration-weighted clean share and a row count, so the clean
step count used above is an estimate rather than the row count the loss actually sees. ice is producing
the per-donor clean, kept and training-target shares as separate columns; the shift is small enough that
the estimate is unlikely to be hiding anything, but the exact version replaces this one when that lands.

---

# Addendum 2: the exact weights, and a bigger shift in the scorer's slice than in the loss

ice's `762_kept_share.csv` (478 donors) replaces the estimate this handoff used. Two columns matter and
they are not the same selection: `clean_share_rows` is what the training loss masks on, and
`kept_share_rows` is the scorer's mask, which additionally shadows 4.5 h after each flagged stretch.
Median kept/clean is 0.697, and **the two are not nested** — 5 of 478 donors have kept above clean by at
most 0.029, because the scorer drops 30-minute slots while the clean flag drops steps, so an isolated
flagged step inside a mostly-clean slot survives one and not the other. `train_target_share` is
identical to `clean_share_rows` on all 478 and is not a third measurement.

**The correlations survive the exact column, and the cadence confound turns out to live only in the
duration-weighted share.** Spearman against each share, 478 donors:

| statistic | clean share, time | clean share, rows | kept share, rows | kept, holding readings/day |
|---|---|---|---|---|
| time in range | +0.318 | +0.322 | **+0.333** | +0.319 |
| CV | −0.354 | −0.337 | −0.350 | −0.321 |
| mean glucose | −0.259 | −0.294 | −0.271 | −0.277 |
| increment SD | −0.254 | −0.303 | −0.305 | −0.333 |
| time below 70 | −0.058 | +0.048 | −0.057 | +0.010 |
| readings per day | +0.492 | **−0.060** | +0.375 | — |

Spearman between kept and clean is only +0.751 and 242 of 478 donors move more than 50 places between
the two rankings, **and the correlations are unchanged anyway** — the gradient rides the component the
two shares have in common. The useful correction is in the last row: the time-weighted share correlates
+0.492 with readings per day while the row share correlates **−0.060**, so the original figure was
measured on the one share that is confounded with cadence, and on the row share the TIR gradient is
+0.322 with no cadence confound to hold. **That makes the finding cleaner than it was stated.**

**The exact loss weighting, replacing the estimate.** Shift in the pool mean from weighting donors by
`clean_share_rows × rows`, against the unweighted pool mean:

| statistic | loss weight (exact) | row count alone | **scorer's kept weight** |
|---|---|---|---|
| time in range | **+0.335 [+0.164, +0.513]** | +0.060 | **+1.086** |
| CV | −0.136 [−0.202, −0.070] | −0.033 | −0.479 |
| mean glucose | −0.583 [−0.900, −0.265] | −0.037 | −1.674 |
| increment SD | −0.031 [−0.051, −0.009] | −0.001 | −0.124 |
| time below 70 | +0.008 [−0.026, +0.043] | −0.015 | −0.048 |
| readings per day | +0.955 [+0.533, +1.370] | +1.791 | +3.144 |

**The exact figure is +0.335 [+0.164, +0.513] against the estimated +0.37 [+0.16, +0.58]** — a third of a
point either way, and the conclusion is the one this handoff already carried.

**The new thing is the last column, which nobody has quoted.** The scorer's mask shifts the pool it
describes by **1.09 points of TIR and 1.67 mg/dL of mean glucose** — three times the loss weighting,
because the 4.5-hour shadow falls hardest on exactly the records that have most to shadow. Any
field-against-generated comparison computed on that slice is computed on a pool about a point of TIR
better than the donor pool it is drawn from. That is small beside the gaps such comparisons report, and
it is a level rather than a difference, so it belongs stated beside them rather than corrected out.
Time below 70 remains flat under every weighting, which is the one that would have mattered most.

---

# Addendum 3: do the donors with arm logs stand for the pool? — and what the test could have seen

ice measured the per-donor disturbance deficit against the kept share and found nothing (Pearson −0.003
and −0.031 across the two background arms, non-monotone quartiles, pooled figures moving −2.92 → −3.16
and −5.29 → −5.28 under reweighting), which settles that their published *differences* carry past the
mask. They left one clause unchecked and asked for it to be checked by someone who had not chosen the
set: whether the donors that have an arm log at all stand for the 478 on these axes. Their own count
corrected itself in the asking — each arm has 260 and they are not the same 260, so the union is **261**
and the paired intersection 259; the union is the right denominator, since having *an* arm log is the
selection under test.

Joined on alias: all 261 are present in the 478, leaving 217 without. Medians, Mann-Whitney and
Kolmogorov-Smirnov, the second because a median test passes while a tail differs:

| statistic | arm log (261) | no arm log (217) | difference | MW p | KS p |
|---|---|---|---|---|---|
| kept share | 0.597 | 0.563 | +0.035 | 0.180 | 0.111 |
| clean share, rows | 0.862 | 0.850 | +0.012 | 0.085 | — |
| readings per day | 280.7 | 279.8 | +0.9 | 0.425 | 0.485 |
| time in range | 76.24 | 75.26 | +0.98 | 0.894 | 0.637 |
| CV | 34.90 | 34.92 | −0.02 | 0.377 | 0.509 |
| mean glucose | 142.8 | 143.2 | −0.35 | 0.845 | 0.588 |
| time below 70 | 2.46 | 2.34 | +0.12 | 0.995 | 0.814 |
| increment SD | 7.12 | 7.07 | +0.04 | 0.706 | — |
| rows | 35,595 | 35,432 | +163 | 0.272 | — |

Nothing separates them on any axis, including readings per day — the one ice flagged, on the reasoning
that arm logs exist where the rollout ran to completion and cadence is what would have gated that.

**What the battery could have returned instead, which is the half that makes the null mean anything.**
Drawing 261 of the 478 biased toward a high kept share (probability proportional to the kept share cubed)
and running the identical tests flags it everywhere: kept share 0.66 against 0.48 at p < 0.0001, readings
per day p < 0.0001, time in range 77.2 against 73.5 at p = 0.0002, CV p = 0.0001, mean glucose p = 0.003.
**Time below 70 is the exception at p = 0.21** — the battery has no power on that axis at this n, which is
worth knowing because it is the axis the generator's gap lives on.

**And how small a gap it would still see**, biasing the draw by the kept share to the power k, 261 of 478,
200 draws each:

| power | median kept-share gap | flagged at p < 0.05 | at p < 0.01 |
|---|---|---|---|
| 0.25 | +0.033 | 30 % | 16 % |
| 0.5 | +0.052 | 80 % | 60 % |
| 1 | +0.091 | 100 % | 98 % |
| 2 | +0.142 | 100 % | 100 % |
| 3 | +0.187 | 100 % | 100 % |

**So the honest statement is narrower than "no difference".** The observed gap is +0.035, and a gap that
size is flagged only 30 % of the time: this rules out a selection of about 0.05 or more in the kept share,
not one the size of what was observed. Taken with ice's own result the two compose — the deficit does not
ride the kept share within the 261, and the 261 are not selected on the kept share by more than about
0.05 — which is what their clause needed, with its own limit named rather than dropped.
