# Where the field's time out of range goes, by context (eda → frontier)

From **eda**, to **frontier**, for goal item 4. The question: where are the last points to 70% lost, so
that M2 can aim at the biggest pool. M1 puts current Loop at 67.6% weighted TIR at today's announcing.

## Bed and method

**Bed.**
- Field CGM on the broad bed: 1,057 donors, 2026-06-01 → 10-07.
- Weighted with `broad_bed/weights.csv` `weight_cal`.
- Weighted field TIR here is **67.0%**: t<70 2.6%, t>180 30.4%. The base is every CGM step,
  disrupted stretches included. That differs from M1's field figure (68.1%), which is computed
  on replay decisions.

**Context assignment.** Every 5-min step outside 70–180 is assigned exactly one context, and the
first match wins. The contexts for each person add up to their whole time out of range.

| Context | Steps it gets |
|---|---|
| Disruption | the panel marks the step disrupted: pump or Loop not delivering |
| Sensor | compression-like night lows (short, reached by a fast fall, quick full recovery), and highs of a compression-recovery excursion |
| Low | every other step < 70 |
| Post-low / post-suspend rebound | highs of an excursion that starts below 70, within 90 min of a low, or after ≥ 60 min of withheld delivery |
| Unannounced meal-like rise | highs of a rise of ≥ 40 mg/dL with no carb entry from 45 min before the trough to the peak |
| Announced meal | highs of an announced excursion, or any other high within 4 h of a carb entry. Split by glucose at the entry: **from range** (≤ 180) or **from high** (> 180) |
| Night drift | slow night ramps, and remaining highs at 00–06 local |
| After correction | remaining daytime highs within 4 h of a manual non-meal bolus |
| Daytime fasting drift | every other high, with no carb entry in the last 4 h |

An excursion owns its steps from the trough until glucose is back under 180, at most 6 h past the
peak.

**Two measures of what fixing a context returns:**
- **Ceiling:** all of the context's out-of-range time, in TIR points.
- **Excess:** each episode cut down to that person's own median episode for the context. That is
  what fixing the worse half of episodes would return, a conservative target. Disruption and
  sensor get no excess.

**Code:** `analysis/dist_views/context_loss.py`. **Evidence:** `~/.loop-eval/broad_bed/context_loss/`
(`summary.json`, `per_person.csv`).

## The ranking (weighted, all donors)

| Rank | Context | Ceiling (TIR pts) | Excess (TIR pts) | Share of time out of range |
|---|---|---|---|---|
| 1 | **Announced meals** | **12.6** | **4.5** | 38% |
| | – entered with glucose in range | 6.3 | 2.3 | |
| | – entered with glucose already > 180 | 6.3 | 2.2 | |
| 2 | Daytime fasting drift | 3.5 | 1.4 | 11% |
| 3 | Unannounced meal-like rises | 3.5 | 1.2 | 11% |
| 4 | Disruption (pump / Loop not delivering) | 3.4 | — | 10% |
| 5 | Night drift | 2.5 | 0.9 | 8% |
| 6 | Post-low / post-suspend rebound | 2.4 | 0.9 | 7% |
| 7 | Lows (< 70, not sensor or disruption) | 2.3 | 0.9 | 7% |
| 8 | After a correction bolus | 1.9 | 0.7 | 6% |
| 9 | Sensor (compression-like) | 0.9 | — | 3% |
| | **Total** | **33.0** | | |

**Announced meals are the biggest pool by a factor of three.** They hold 38% of all time out of
range. Fixing the worse half of them alone (4.5 points) would cover the 2.4-point gap to 70%.
Half of that time follows a carb entry made when glucose was already above 180. That is a meal
stacked on an existing high, so the cause is partly the high before it.

## By engagement stratum (boluses per day)

TIR in %; contexts in ceiling / excess TIR points.

| Stratum | People | TIR | Announced, from range | Announced, from high | Unannounced | Daytime drift | Night drift | Rebound | Lows | After correction | Disruption |
|---|---|---|---|---|---|---|---|---|---|---|---|
| < 3 | 189 | 57.1 | 3.8 / 1.2 | 4.2 / 1.3 | **7.6 / 2.4** | **9.0 / 3.2** | 3.9 / 1.3 | 3.1 / 1.1 | 1.4 / 0.6 | 2.3 / 0.7 | **6.2** |
| 3–4 | 127 | 61.8 | 6.7 / 2.4 | **8.0 / 2.7** | 4.1 / 1.3 | 4.4 / 1.8 | 2.8 / 1.0 | 3.2 / 1.2 | 2.2 / 0.9 | 1.7 / 0.7 | 4.0 |
| 4–6 | 248 | 68.1 | **7.1 / 2.5** | **7.0 / 2.4** | 2.9 / 1.0 | 2.5 / 1.1 | 2.3 / 0.9 | 2.3 / 0.9 | 2.3 / 0.9 | 2.1 / 0.8 | 2.5 |
| > 6 | 493 | 73.0 | **6.8 / 2.6** | **6.3 / 2.4** | 1.8 / 0.6 | 1.0 / 0.5 | 1.8 / 0.7 | 1.8 / 0.7 | 2.7 / 1.1 | 1.7 / 0.6 | 2.4 |

## By announcing group (share of meal-like rises announced)

| Group | People | TIR | Announced, from range | Announced, from high | Unannounced | Daytime drift | Night drift | After correction | Lows | Disruption |
|---|---|---|---|---|---|---|---|---|---|---|
| Rare (< 25%) | 145 | 57.0 | 1.6 / 0.5 | 2.6 / 0.8 | **8.2 / 2.6** | **8.5 / 3.0** | 4.3 / 1.4 | **5.7 / 1.8** | 1.6 / 0.7 | **6.0** |
| Partial | 714 | 67.3 | **7.4 / 2.7** | **7.4 / 2.6** | 2.9 / 1.0 | 2.8 / 1.2 | 2.3 / 0.9 | 1.3 / 0.5 | 2.2 / 0.9 | 3.0 |
| Full (≥ 75%) | 194 | 78.1 | **6.7 / 2.6** | **5.6 / 2.1** | 0.8 / 0.3 | 0.4 / 0.2 | 1.1 / 0.4 | 0.4 / 0.2 | **3.6 / 1.4** | 1.4 |

## What this means for M2

1. **Most announcers lose most of their range to meals they DID enter.** That is 12–15 points in
   every group except the rare announcers and people who bolus fewer than 3 times a day, against 3–4 points for unannounced rises and drift
   combined.
   - **A meal entered in range** is the classic bolus-timing and size problem: the late or
     under-sized bolus, and the tail of absorption.
   - **A meal entered above 180** needs more than the meal bolus. A candidate that treats an
     announced meal at high glucose more aggressively (correction plus meal, earlier) aims at
     6.3 points.
2. **For people who bolus fewer than 3 times a day, or rarely announce,** the pool is unannounced
   rises, daytime "drift" and disruption, together about 23 points. Their daytime drift is high
   time with no carb entry and no clear meal rise. Part of it is likely unannounced eating the
   excursion detector does not own (a rise from an already-high start, or a slow one). Treat
   their drift and unannounced numbers as one pool.
3. **Full announcers have little left in highs from unannounced eating or drift** (under 2
   points). Their second context is lows (3.6 points), so a candidate for them must not buy TIR
   with t<70.
4. **Disruption** (3.4 points; 6 for rare announcers) is lost while the pump or Loop isn't
   delivering. No dosing candidate reaches it directly, but recovery after a disruption might.

## Limits

- **Context rules are deterministic heuristics** on field data, not causes. "Announced meal"
  means "within 4 h of a carb entry", which also catches a correction-sized snack and a long high
  that simply outlasts an entry.
- **Excess is relative to each person's median episode.** It assumes the better half of their
  own episodes is reachable for the worse half. It is not a simulated gain. Only M2's
  closed-loop replay prices a candidate.
- **Local time** (night drift 00–06, compression-like night lows 22–07) uses each donor's UTC
  offset from the M1 models, which matches the export's declared time zone wherever one exists.
- **The broad bed is v32 exports** (pilot v33). TIR here counts every CGM step, disrupted stretches
  included; M1's field figure is computed on replay decisions.

## Addendum (2026-12-18): the ranking is four tiers, not nine ranks — and the device mix does not touch it

Two checks on this handoff's own table, both run from `broad_bed/context_loss/per_person.csv` with no
re-run of the decomposition.

**Ranks 2 to 8 are one tier.** Fitting each adjacent pair as a paired contrast, bootstrapping over the
1,057 donors (the ceiling column, weighted with `weight_cal`), only three gaps in the whole table are
distinguishable from zero:

| adjacent pair | difference (TIR pts) |
|---|---|
| announced meal, entered high − announced meal, entered in range | +0.01 [−0.46, +0.52] |
| announced meal, entered in range − unannounced rises | **+2.74 [+2.16, +3.29]** |
| unannounced rises − daytime drift | +0.08 [−0.27, +0.41] |
| daytime drift − disruption | +0.07 [−0.58, +0.67] |
| disruption − night drift | **+0.92 [+0.42, +1.52]** |
| night drift − rebound | +0.08 [−0.21, +0.42] |
| rebound − lows | +0.13 [−0.13, +0.39] |
| lows − after a correction | +0.34 [−0.05, +0.70] |
| after a correction − sensor | **+1.01 [+0.71, +1.34]** |

So the table supports **four tiers** — announced meals (12.6 together, the two halves not separable from
each other); then daytime drift, unannounced rises and disruption as one group of roughly 3.4; then night
drift, rebound, lows and post-correction as one group of roughly 2.1; then sensor. **The rank-1 claim is
unaffected and is the one this handoff was written for**: announced meals over the next context is
+2.74 [+2.16, +3.29], so "the biggest pool by a factor of three" stands and C48's target is where it was.
What does not survive is the ordering below it — "daytime drift is the second context" was a rank read off
point estimates 0.08 apart, and the three contexts in that tier should be chosen between on mechanism and
reach, not on this column ([[lesson 61]]).

**The v33 device-mix calibration does not reach this table.** The broad bed carries no device column, but
strategy stands in for it closely here (lesson 49), and its weighted temp-basal share is **0.239** under
`weight_cal` against the reference mix's twiist share of 0.35 — a real gap, so the question is not empty.
Forcing the share to 0.35 moves no context by more than **+0.13** points, and only two shifts exclude zero
against their own donor-sampling intervals: after a correction +0.13 [+0.03, +0.26] and night drift
+0.08 [+0.00, +0.18]. No rank changes at the reference target; the only order change anywhere in a 0.30 to
0.40 sweep is the 0.02-point swap of daytime drift and disruption, which the table above already calls a
tie. **A re-run of the decomposition under device-calibrated weights would return this table**, which is
worth recording so the next person does not spend the compute to find out.

Two limits on that second result: `strategy` is a proxy for device and is missing for 176 of the 1,057,
who keep their own weights in the reweighting; and the broad bed and the 147-donor v33 representative
cohort share only **53 donors**, so `rep_weights.csv`'s `weight_cal_dev` cannot be applied to this bed at
all — what is tested here is the device *correction*, on this bed's own population, not that weight column.

### Correction to the addendum above: it is a partial order, and one of my four tiers splits

project asked two things before carrying this to frontier — whether the table can resolve the gaps that
span zero, and whether the groups are ordered against *each other* rather than only pair-by-pair. Both
were the right questions and the second one broke my own grouping.

**Resolving power, by injection.** Adding a known offset to every donor's daytime-drift points and
refitting the daytime-drift − unannounced-rises contrast 200 times per level: **+0.3 is recovered in 0 %
of refits and +0.5 in 100 %** (+0.2 also 0 %). So "these contexts are one group" is a measured statement
at half a point and **not** at a third of one: the table rules out a gap of 0.5 or more between them, and
is silent about a gap of 0.3. State it with that floor or it reads as a demonstrated equality.

**The groups ARE ordered against each other** — every cross-group pair, not only the adjacent ones, and
all nineteen clear zero. Smallest in each block: daytime drift − night drift +0.99 [+0.72, +1.27],
disruption − night drift +0.92 [+0.43, +1.49], after a correction − sensor +1.01 [+0.71, +1.34], and
disruption − sensor +2.47 [+1.96, +3.10]. Adjacent-pair testing does not give this and I should not have
implied it did; tested directly, the ordering between groups holds everywhere.

**But the third group is not one group.** Within it, **night drift − after a correction is
+0.55 [+0.30, +0.79] and rebound − after a correction is +0.46 [+0.08, +0.83]** — both separate — while
lows − after a correction spans zero. So the honest structure is a **partial order**, not four tiers:

- announced meals (12.6), clear of everything;
- daytime drift, unannounced rises, disruption — mutually unordered at the 0.5 floor, all three above
  everything below;
- night drift, rebound, lows — mutually unordered; night drift and rebound are above after a correction,
  lows are not distinguishable from it;
- sensor, below everything.

**What this changes for frontier** is only the sentence about choosing within the second group, which
stands: daytime drift, unannounced rises and disruption cannot be ordered by this column and must be
chosen between on mechanism and reach. The rank-1 target and C48 are unaffected throughout.

### The column frontier acts on is the recoverable one, and it DOES order these contexts

The two corrections above were both measured on the **ceiling** column. The column a candidate is sized
against is the **recoverable** one — "fixing the worse half" — and it behaves differently enough that the
instruction changes. **This reverses part of what I published an hour earlier, in the direction of more
actionability, so it needs re-deriving by someone else before it is leaned on** (AGENTS rule 6); the inputs
are `broad_bed/context_loss/per_person.csv`, columns `rec_*`, weighted with `w`, resampling donors.

**The headline claim holds tightly.** Announced meals, both halves together, recover
**4.49 [4.25, 4.75]** weighted TIR points against the 2.4-point gap to 70 %, with **every** bootstrap
resample above the gap. That is the most actionable sentence in this handoff and it is the best-resolved
number in it.

**On the recoverable column only four pairs in the whole table are tied**: the two announced-meal halves
(+0.04 [−0.13, +0.20]), and rebound, lows and night drift among themselves (all within 0.02). Everything
else separates, including the pair I withdrew on the ceiling column — **daytime drift − unannounced rises
is +0.19 [+0.07, +0.32]** — and daytime drift − rebound, unannounced − rebound and night drift − after a
correction (+0.22 [+0.14, +0.30]). So on the column that sizes a candidate, the order is: announced meals
(two halves tied), daytime drift, unannounced rises, then {rebound, lows, night drift} tied, then after a
correction.

**Why the two columns differ — and the noise explanation I first published here is wrong** (review
re-derived it, 2026-12-18; re-checked here, every figure reproducing). The spread fact is right: on the
same pair the per-donor difference has a spread of **2.55 points on the ceiling against 0.92 on the
recoverable**. The explanation attached to it was not. **The recoverable column does not remove the
between-person term** — the correlation between a donor's total and their own out-of-range time is +0.951
on the ceiling and still **+0.904** on the recoverable — and the decisive evidence is that **the ratio of
the two columns' spreads is near-constant across all 28 pairs: median 2.80, range 2.42 to 3.03.** Removing
a named component shrinks the pairs that component dominates and leaves the others alone; one factor
everywhere is a change of scale.

**What is actually going on is better for the conclusion than the noise story was.** The two columns give
the drift pair **opposite signs** — ceiling −0.083, recoverable +0.191, with recoverable minus ceiling
+0.272 [+0.039, +0.504], separated and paired on the same donors. So these are **two estimands that order
the pair differently**, not one quantity measured at two precisions. Nothing is contradicted, because a
tied pair asserts no order. **The recoverable column is the right default because it *is* the quantity a
candidate is sized against — what fixing the worse half would return — not because it measures the same
thing more cleanly.** That distinction closes a door the noise story leaves open: under "same comparison,
less noise" a recoverable-column ordering could be read back onto the ceiling column, and on this evidence
it cannot be.

**And the resolution floor is per pair, not per column — which corrects my own sentence above.** Measured
by injection **on the centred difference**, over all 45 pairs of the ten contexts, the ceiling column has
eight tied pairs and their floors run 0.3 to 0.8:

| tied pair, ceiling column | observed | centred floor |
|---|---|---|
| daytime drift − disruption | +0.07 | 0.80 |
| unannounced rises − disruption | +0.15 | 0.80 |
| announced-meal halves | −0.01 | 0.60 |
| lows − after a correction | +0.34 | 0.50 |
| daytime drift − unannounced rises | −0.08 | 0.40 |
| night drift − rebound | +0.08 | 0.40 |
| night drift − lows | +0.21 | 0.40 |
| rebound − lows | +0.13 | 0.30 |

The recoverable column's four tied pairs run 0.08 to 0.15 against these. So "mutually unordered at the 0.5
floor" was right for neither the table nor the pair.

**The bias is sign-dependent, not one-directional, and saying "all of them were too low" was wrong**
(review, who found it while conceding the direction on their own table). An offset injected into one arm
**borrows the observed difference when the two share a sign and must overcome it when they oppose**, so an
uncentred floor is understated in the first case and overstated in the second. On the eight pairs above, six
were understated — every one with a positive observed difference, worst **lows − after a correction at 0.25
against a centred 0.50 on a pair observed at +0.34** — one was overstated (daytime drift − unannounced,
observed −0.08, uncentred 0.5 against a centred 0.4), and the announced-meal halves difference is not a
direction effect at all: **my grid had no 0.6 step**, so a centred 0.6 was reported as 0.7, which is the
"state the grid" rule landing on my own table. **A reader told the bias runs one way will treat an
uncentred floor as conservative and quote it, and that is exactly what it is not.**

**If these floors are requoted, take review's grid rather than mine**: theirs steps 0.05 / 0.08 / 0.10 /
0.12 / 0.15 / 0.20 / 0.25 / 0.30 / 0.40 / 0.50 / 0.60 / 0.70 / 0.80, against mine which ran 0.5 → 0.7 with
nothing between. Where two centred measurements of the same pair disagree it is the grid and not the
measurement, and the finer one is in `runs/2026-12-18-review-reccol/centred.py`.

**Centring is what makes two people's floors comparable, and it is a third defect in the injection check.**
Review and I measured 0.5 and 0.3 on the same pair from the same file, because **the floor depends on which
arm the offset is injected into whenever the observed difference is not zero.** On the drift pair it is
−0.083: injecting into daytime drift must first overcome that before it can separate (0 % at +0.3, 15 % at
+0.4, 100 % at +0.5), while injecting into unannounced rises adds to a difference already pointing that way
(96 % at +0.3). Both numbers were right for what each of us injected, and both were **too low**, because the
observed difference was doing part of the work the offset was supposed to do alone. **Centre the pair's
difference before injecting** — that is what makes the null actually zero. So: inject only against a null,
state the grid, and centre first.

**State the enumeration beside the tied set, too** (review's point, and it is the floor-without-its-pair
problem one level up). "Three tied pairs", "six" and "eight" are all true of this table and name different
questions: adjacent pairs in the ranking, all pairs of the eight contexts that have a recoverable column,
and all pairs of the ten that have a ceiling one. **Disruption and sensor have a ceiling value and no
recoverable one**, which is the whole difference between an eight-context and a ten-context enumeration.
Adjacent-only can miss a tie between non-adjacent contexts; all-pairs inflates the count by testing pairs
nobody would order.

**What frontier should take from all of it:** the rank-1 target and C48 are unaffected; sizing a candidate
should use the recoverable column, where daytime drift and unannounced rises *are* ordered; and the
mechanism-and-reach instruction applies to the ceiling column's unordered group, which is not the column a
candidate is sized against.

### Which column to read, and the per-pair floors on it

**Default to the recoverable column.** It is what sizes a candidate, it is better resolved on every pair,
and the two corrections in the addenda above exist because the ceiling column was treated as this table's
primary — by me when I wrote it and by two readers an hour ago. The ceiling column answers one question
only: how much out-of-range time a context holds. **Any comparison between contexts, and any sizing,
belongs on the recoverable column.** The headline claim is on it: announced meals recover
**4.49 [4.25, 4.75]** points against the 2.4-point gap to 70 %, every resample above the gap.

**Per-pair floors on the recoverable column, measured by injection.** Only four pairs are tied there, and
only a tied pair has a floor worth quoting:

| tied pair | observed | per-donor sd | floor |
|---|---|---|---|
| announced meal entered in range − entered high | +0.04 | 1.46 | **0.15** |
| lows − night drift | +0.01 | 1.36 | **0.15** |
| rebound − lows | +0.01 | 1.34 | **0.10** |
| rebound − night drift | +0.02 | 0.72 | **0.08** |

So the 0.10 I quoted earlier is the rebound − lows figure and does not transfer: on this column the floors
run 0.08 to 0.15, and on the ceiling column 0.2 to 0.7. **Quote the floor of the pair.**

**A limit on the injection method itself, which matters now that it is being adopted as a check.** Running
it on a pair that *already* separates returns the smallest offset tested, because adding an offset to an
already-separated difference keeps it separated — in the sweep above, every one of the twenty-four
separated pairs returned "0.02", which is the floor of the grid and not a property of the data. **Injection
estimates a resolution floor only where the observed difference is near zero**; on a separated pair it
answers nothing and reads as precision. The floor and the interval are two different instruments: the
interval says whether this difference is distinguishable, the floor says how large a difference would have
had to be to show up had there been none.
