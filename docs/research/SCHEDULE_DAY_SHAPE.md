# What the shape of a person's day schedules is worth

Status: findings, 2026-12-18; §5 added 2026-12-20 and it changes how §2–§4 must be read; §5.1 added
2026-12-24, closing the one candidate §5 left standing. Open for review; the design proposals in §7
are untested.

**Read §5 first.** Sections 2–4 are raw, unmatched numbers. At equal lows the hour-resolved effect is
absent across the population and survives only inside the most-shaped quartile, where it is a
redistribution between night and evening that nets to zero over the day.

## 1. Why this document exists

Three separate measurements said the basal, insulin-sensitivity and carb-ratio day schedules people
actually carry are worth close to nothing against the same schedules flattened to the person's own
daily mean:

| body | ΔTIR of the schedules as set, vs flat | population |
|---|---|---|
| replay | +0.27 mean, +0.16 median | 1012 people, 28-day windows |
| ICE generator | −0.57 mean, −0.27 median | 332 person-trainings (166 donors × 2) |
| additive simulator | −0.09 and −0.40 across two draws, 0.00 median | 112 people × 2 draws |

All measured. From those three numbers this role concluded that day shape is not a lever. **That
conclusion was wrong, and this document retracts it.** The user's position — that useful daily
patterns exist and that the dosing engine should exploit them, by some approach other than the one
tested — is the one the evidence supports once the day is resolved by hour.

The error was not in the measurements. It was reporting a whole-day average of a quantity whose
hourly components have opposite signs, over a population a sixth of which has no shape to remove.

## 2. The whole-day average is cancellation, not absence

Flat-minus-deployed ΔTIR by local hour, 1041 people, all measured. **Negative means the deployed
shape earned range in that hour.**

| local hour | all three schedules flat | basal flat only | sensitivity flat only | carb ratio flat only |
|---|---|---|---|---|
| 00 | +0.174 | +0.033 | +0.126 | +0.072 |
| 01 | +0.310 | +0.089 | +0.173 | +0.098 |
| 02 | +0.262 | +0.204 | +0.066 | +0.069 |
| 03 | +0.192 | +0.105 | +0.102 | +0.063 |
| 04 | −0.017 | −0.025 | −0.004 | +0.033 |
| 05 | +0.073 | +0.039 | +0.064 | −0.014 |
| 06 | +0.112 | +0.139 | +0.114 | −0.131 |
| 07 | +0.014 | +0.138 | +0.080 | −0.158 |
| 08 | −0.052 | +0.104 | +0.145 | −0.207 |
| 09 | −0.202 | +0.045 | +0.093 | −0.230 |
| 10 | −0.260 | +0.023 | +0.036 | −0.257 |
| 11 | −0.255 | −0.029 | +0.015 | −0.175 |
| 12 | −0.321 | −0.088 | −0.044 | −0.148 |
| 13 | −0.401 | −0.162 | −0.062 | −0.113 |
| 14 | −0.585 | −0.297 | −0.095 | −0.141 |
| 15 | −0.731 | −0.453 | −0.119 | −0.120 |
| 16 | −0.649 | −0.454 | −0.166 | −0.057 |
| 17 | −0.704 | −0.496 | −0.119 | +0.027 |
| 18 | −0.790 | −0.582 | −0.176 | +0.067 |
| 19 | −0.744 | −0.597 | −0.190 | +0.073 |
| 20 | **−0.809** | −0.671 | −0.186 | +0.100 |
| 21 | −0.802 | −0.651 | −0.184 | +0.106 |
| 22 | −0.616 | −0.505 | −0.105 | +0.110 |
| 23 | −0.172 | −0.255 | +0.023 | +0.057 |

The hourly swing is about ±0.8 TIR — roughly five times the +0.16 median it averages to. Three
patterns in it, all measured:

- **The evening shape earns, strongly, and basal carries it.** From 14:00 to 22:00 the deployed
  shape is ahead, peaking at −0.81 at 20:00, of which basal alone is −0.67.
- **The overnight shape costs.** From 00:00 to 03:00 flattening *gains* +0.17 to +0.31. Whatever
  people encode overnight is worse than their own daily mean.
- **Carb ratio and basal earn in different parts of the day.** Carb ratio earns in the morning
  (−0.16 to −0.26 across 07:00–10:00) and loses in the evening (+0.07 to +0.11); basal is the
  reverse. The morning carb-ratio tightening people do is doing real work.

So the day contains structure of both signs, in channel-specific places, and summing it over 24
hours destroys the finding.

## 3. The more shape a person carries, the more it earns them

The second reason the population average is small: **15% of these people have a basal schedule with
a median daily max/min below 1.05** — essentially flat already — so flattening is a null operation
for them and contributes an exact zero. This is why the per-person medians in §2's bands are 0.000
while the means are large.

Splitting on how shaped the person's own basal schedule is (median daily max/min over the window)
gives a monotone dose–response. All measured; negate the sign to read it as "the shape earned this".

| quartile | n | median max/min | whole-day ΔTIR | median | share the shape earned on |
|---|---|---|---|---|---|
| Q1 flattest | 262 | 1.00 | −0.128 | −0.014 | 52% |
| Q2 | 273 | 1.33 | −0.158 | −0.147 | 62% |
| Q3 | 278 | 1.78 | −0.280 | −0.242 | 62% |
| Q4 most shaped | 228 | 2.91 | **−0.592** | −0.438 | 68% |

Spearman correlation of whole-day ΔTIR with basal spread: **−0.172** (n = 1041); with basal
coefficient of variation −0.180. Sensitivity and carb-ratio variation correlate weakly (−0.089,
−0.065).

This is a lever test, not an association (AGENTS.md rule 11): the shape axis is intervened on
directly — it is removed and the same window re-run — rather than observed.

## 4. In the most-shaped quartile the two bands are large and opposite

Flat-minus-deployed, by band, 1033 people with a finite spread. All measured.

**Evening, 17:00–22:00**

| quartile | n | ΔTIR | Δt<70 | insulin ratio |
|---|---|---|---|---|
| Q1 flattest | 260 | −0.282 | −0.013 | 0.994 |
| Q2 | 275 | −0.392 | −0.070 | 0.997 |
| Q3 | 278 | −0.763 | −0.112 | 1.004 |
| Q4 most shaped | 220 | **−1.794** | −0.325 | 1.002 |

**Night, 00:00–04:00**

| quartile | n | ΔTIR | Δt<70 | insulin ratio |
|---|---|---|---|---|
| Q1 flattest | 260 | −0.083 | −0.010 | 1.003 |
| Q2 | 275 | +0.187 | −0.002 | 1.002 |
| Q3 | 278 | +0.183 | +0.002 | 1.012 |
| Q4 most shaped | 220 | **+0.666** | +0.069 | 1.084 |

Reading the most-shaped quartile:

- **Evening: +1.79 TIR earned at unchanged insulin** (ratio 1.002 — the shape redistributes insulin
  within the band rather than adding any), **at a cost of +0.33 time below 70.** The exchange rate
  is about 5.5 TIR per point of time below 70.
- **Night: 0.67 TIR lost**, while the deployed shape delivers 8.4% *less* insulin in the band than
  flat does, and saves only 0.07 time below 70. People's overnight basal reduction is costing them
  range and buying very little low-side safety.

Those two are the whole story of the +0.59 whole-day figure for this quartile: a large evening gain
minus a moderate night loss.

**The evening gain is not low-side free**, and that matters because of §6. It is, however, earned at
constant insulin, which the insulin-amount dial is not.

> **Superseded by §5.** At equal lows this quartile's evening gain is −0.669, not −1.794, and its
> night loss is +1.043, not +0.666; the two cancel to −0.008 over the day. The numbers in this
> section are the raw, unmatched ones.

## 5. At matched lows, the effect is confined to the most-shaped quartile and nets to zero

Everything in §2–§4 compares the deployed schedules against flat schedules at *whatever lows each arm
happens to produce*. §4 prints the band-level Δt<70 so the trade is visible, but it does not equalize
it. This section does: each person's flattened arm is re-run across its own insulin dial — ×0.80 to
×1.20 in steps of 0.05, the same multiplier on basal, sensitivity and carb ratio, on top of the same
flattened schedules — and moved along that dial until its **whole-day** time below 70 equals the
deployed arm's. Dial curves that are not monotone in time below 70 are projected isotonically rather
than dropped. All measured, 2026-12-20.

Bands here are `night 00–03`, `morning 07–10`, `midday 11–13`, `evening 14–22`, `late 22–23` on the
person's local clock, which is **not** the 17–22 and 00–04 of §4; the two are not interchangeable.

**Population screen: 150 people sampled with a fixed seed from the 1042, 1,200 replays of 28 days,
0 failures. 146 of 149 matched inside the dial** (one donor dropped outright: every arm of it is empty
once the disruption mask is applied).

| band | raw | matched | 95% CI |
|---|---|---|---|
| night 00–03 | +0.179 | +0.431 | −0.268 … +1.124 |
| morning 07–10 | −0.023 | +0.213 | −0.234 … +0.677 |
| midday 11–13 | −0.271 | +0.288 | −0.167 … +0.773 |
| evening 14–22 | −0.537 | −0.030 | −0.536 … +0.421 |
| late 22–23 | −0.073 | +0.391 | −0.202 … +0.988 |

Whole day, flat minus deployed: raw −0.171, **matched +0.211** (CI −0.054 … +0.486, median +0.007,
flat ahead for exactly 50% of people). The dose–response of §3 goes with it: Spearman of basal max/min
against whole-day flattening cost moves from −0.112 (p = 0.18 at this n) to **−0.006 (p = 0.94)**.

**Most-shaped quartile, run whole: all 291 people with basal max/min ≥ 2.0** (the population's 75th
percentile over the 1042), 2,040 further replays, 0 failures, 281 matched inside the dial.

| band | raw | matched | 95% CI | 99% CI | Δt<70 in band |
|---|---|---|---|---|---|
| night 00–03 | +0.683 | **+1.043** | +0.452 … +1.647 | +0.279 … +1.845 | +0.130 |
| morning 07–10 | −0.323 | +0.052 | −0.426 … +0.534 | −0.569 … +0.678 | +0.107 |
| midday 11–13 | −0.802 | −0.262 | −0.784 … +0.267 | −0.951 … +0.417 | +0.034 |
| evening 14–22 | −1.314 | **−0.669** | −1.124 … −0.210 | −1.269 … −0.078 | −0.197 |
| late 22–23 | −0.666 | +0.022 | −0.554 … +0.595 | −0.732 … +0.800 | −0.122 |

Whole day, flat minus deployed: raw −0.502, **matched −0.008**. The evening gain and the night loss
cancel almost exactly.

Both intervals that exclude zero do so at 99% as well as 95%, which matters because five bands are
tested. The three lower quartiles, from the 150-person screen (n = 112), show nothing in any band —
night +0.255, morning +0.215, midday +0.199, evening +0.291, late +0.510, whole day +0.265, every
interval spanning or sitting above zero. So the effect is a property of people whose own schedules
carry a lot of shape, not of the population.

**What this means.**

- The headline of §2 — the evening shape earns range, the night shape costs it — is a **low-side
  artifact at population level**. At equal lows there is no diurnal effect for three quarters of
  people.
- Inside the most-shaped quartile the structure is real and survives a conservative interval, but it
  is a **redistribution, not a gain**: 0.67 TIR earned in the evening against 1.04 TIR lost overnight,
  netting −0.008 over the day. The deployed overnight basal reduction is the losing half.
- **The band split is not itself low-neutral.** Matching equalizes lows over the whole day, so lows
  can still move between bands, and they do: the deployed shape's evening range gain comes with 0.197
  points *more* evening time below 70 than its matched comparison, while flattening the night gains
  range with 0.130 points more night lows. Any band figure here has to be read beside its own Δt<70
  column; the whole-day net is the only low-neutral number in the table.
- What this left to test was narrower and more specific than §6 proposed: **drop the overnight
  reduction for people who carry a lot of basal shape, keep their evening elevation**, and score it
  whole-day at matched lows. That arm has now been run — §5.1. Nothing in this section supports
  applying a population shape to everyone.

**Method note worth carrying.** The first version of this sweep moved the flattened arm *upward only*,
on the assumption that flattening gives up lows which matching must hand back. For 64 of 150 people
the deployed arm has fewer lows than the flattened arm already at ×1.00, so only 83 fell inside a
one-sided dial — and those 83 are exactly the people whose low-side difference has one sign. Scored
that way the whole-day figure read +0.948 and every band landed between +0.858 and +1.267. Same data,
same scorer. `LESSONS.md` lesson 13 records the check: print how many people fall below, inside and
above the dial before scoring anything.

### 5.1 The candidate §5 left standing, tested: the two halves do not separate

Run 2026-12-24. The arm keeps the evening elevation exactly as deployed and removes only the overnight
reduction: inside local 00:00–04:00 the basal rate is raised to the day's own average wherever it sits
below it, and nothing else moves — not the rest of the basal day, not sensitivity, not carb ratio. Basal
only on purpose, so the ISF-regime dependence recorded in §5 cannot be read into the answer. The night
window is the same 00–03 band the overnight loss was measured in rather than a wider trough chosen after
seeing it. 291 people, nine dial points each, 2,619 replays of 28 days, 0 failures; all 291 matched
inside the dial. Positive now means **removing the overnight reduction earned range**, the opposite of
the convention in the table above, because the arm and the comparison have swapped places.

| band | raw | matched | 95% CI | 99% CI | Δt<70 in band |
|---|---|---|---|---|---|
| **night 00–03** | +0.446 | **+0.291** | +0.095 … +0.488 | +0.054 … +0.543 | +0.032 |
| morning 07–10 | +0.183 | +0.084 | −0.024 … +0.202 | −0.050 … +0.240 | +0.015 |
| midday 11–13 | +0.017 | **−0.222** | −0.357 … −0.084 | −0.401 … −0.040 | −0.063 |
| evening 14–22 | −0.001 | **−0.230** | −0.377 … −0.087 | −0.412 … −0.032 | −0.065 |
| late 22–23 | +0.017 | −0.185 | −0.361 … +0.013 | −0.414 … +0.087 | −0.078 |

Whole day: raw +0.220, **matched +0.048** (95% CI −0.077 … +0.179, median exactly 0.000, better off for
40% of 291). On the 162 people whose night insulin rises more than 10% — declared before the scores were
read, and a cut on the size of the intervention rather than on its outcome — every figure scales up and
the conclusion does not: night +0.460, midday −0.397, evening −0.383, whole day **+0.079** (CI −0.110 …
+0.282, median −0.018, better off 48%).

**The overnight band gain is real, and it is funded from the rest of the day.** The matching dial is a
whole-day instrument: the arm adds insulin (whole-day delivered ratio 1.0069 before matching), so
equalizing whole-day lows pulls every hour's settings down together, to a median multiplier of 0.997,
and the hours the arm never touched end up running slightly leaner than deployed. That shows up directly
in the Δt<70 column — overnight lows up 0.032 while midday and evening lows fall 0.063 and 0.065 — and
it is why three bands that were not changed lose range. Over the day the two cancel.

**And the night gain is far smaller than §5's night figure: +0.291 against +1.043.** Flattening the whole
schedule gains four times as much overnight as removing the overnight basal reduction does. Whatever the
larger figure is, it is not simply the overnight basal reduction being undone — it includes the flattened
sensitivity and carb-ratio schedules and the rest of the flattened basal day. That is measured here, not
inferred: the two arms differ only in which parts of the schedule they change.

**So this candidate is closed.** Not because the overnight effect is absent — it clears zero at 99% in its
own band, on the pre-declared primary population and again on the secondary — but because at equal
whole-day lows it buys nothing over the day, on either population, with a median of zero.

Three limits travel with it. For 44 of the 291 the arm is a near no-op, because their basal trough is not
overnight at all; the secondary population exists for exactly that reason and agrees. Every band figure
again has to be read beside its own Δt<70 column, since matching is on whole-day lows. And the
intervention is small in whole-day terms — median night insulin +14%, whole-day insulin +2.05% — so this
bounds what removing an overnight reduction is worth, not what any larger overnight change would be.

## 6. What was tested and genuinely failed

None of the above rescues the specific thing this role tested next, and that negative result stands.

**A per-person fixed multiplier on the local clock, fitted on recent history, does not deploy.**
Measured, 140 people, one multiplier per block in the "more insulin" direction (basal × b,
sensitivity ÷ s, carb ratio ÷ c), coordinate descent, clipped to [0.60, 1.60], fitted on one
fortnight and scored on the next:

| arm | ΔTIR vs flat | at matched lows | median | better off |
|---|---|---|---|---|
| their own schedules, as set | +0.47 | +0.04 | +0.14 | 61% |
| best shape, 4 blocks coupled | +0.86 | +0.32 | +0.05 | 52% |
| best shape, 4 blocks independent | +1.30 | +0.25 | +0.34 | 56% |
| best shape, 24 hourly blocks | +0.93 | +0.04 | +0.09 | 52% |
| tuned insulin amount, no shape | +5.67 | +1.58 | +0.63 | 54% |

"Matched lows" moves the flat comparison up its insulin dial until its time below 70 equals the
candidate's, so range cannot be bought with lows. Restricted to people where that match is an
interpolation rather than an extrapolation off the swept range, the insulin-amount arm is +0.31 with
a 0.00 median and 12% of 69 people better off; the shape arms fall between −0.07 and +0.02.

**More history does not fix it.** Same parameterizations fitted on 14, 28, 56 and 84 days, all
scored on the same last 14 days, 140 people, paired against the 14-day fit:

- Insulin level: +5.61 / +5.73 / +5.57 / +5.61. For 72–77% of people the fitted level is identical
  at 14 and 84 days.
- Shape: +0.86 / +1.00 / +0.99 / +1.08; only the 84-day fit clears zero (+0.22 ± 0.19 paired).
- The in-sample/out-of-sample gap does not close: the 4-block shape is +1.66 in-sample against +0.86
  out, and at 84 days +1.65 against +1.08. A noise-limited fit would have improved; this one does
  not.

The reconciliation with §2–§4 is the point of this document: **the population diurnal pattern is
large and consistent, and the per-person fit of that pattern is not recoverable from a fortnight of
one person's data.** Those are compatible, and only the second was tested by the optimizer.

## 7. What the test could not see, and what might capture the pattern

Four limits of the instrument, each of which would hide a real daily pattern. The first three are
structural; all four are hypothesized as explanations, not measured.

1. **The replay body has one insulin sensitivity per person for the whole month.** A genuine daily
   swing in how insulin *acts* cannot be rewarded by construction. By AGENTS.md rule 9 the schedule
   is a controller input that differs between arms deliberately, so this gap distorts the difference
   rather than cancelling out of it. This is the single largest reason a circadian effect could be
   invisible here.
2. **Loop is a feedback controller.** A schedule earns only what it anticipates better than feedback
   reacts. "Shape worth nothing" is consistent with "the loop already absorbs it," which is a
   statement about the instrument.
3. **A clock-indexed multiplier averages away any pattern whose phase moves.** A 07:00 weekday and
   10:00 weekend breakfast is a real pattern that a fixed clock schedule is misaligned against half
   the time. Day-of-week and per-person phase were not separated.
4. **Per-person plain fitting has no pooling.** The §5 search fits each person independently with no
   regularization, shrinkage or population prior, which is exactly the regime where a fortnight is
   too little and a strong, consistent population pattern goes unused.

Four approaches follow, ranked by how much of the measured evidence above supports them. All
hypothesized.

- **Shrink a per-person shape toward the population diurnal shape.** The directly indicated one:
  §2–§4 establish a large, consistent population pattern and §5 establishes that per-person fitting
  of it fails. Partial pooling is the standard answer to exactly that pair of facts, and it is
  cheap — the existing search already produces the per-person fits to shrink.
- **Apply the population pattern with no per-person fit at all.** Remove the overnight reduction,
  keep or strengthen the evening elevation. §4 says the night dip costs 0.67 TIR and saves 0.07
  lows in the most-shaped quartile, which is a bad trade for them. This needs no per-person data and
  so has nothing to overfit. It is testable immediately as a candidate schedule arm.
- **Put the structure in what the controller believes, not in settings.** Per the project's design
  principle, a diurnal term in the forecast or the correction target is a different instrument than
  a settings multiplier, and is not subject to limit 2 in the same way.
- **Condition on state rather than clock**, so a pattern whose phase moves is still captured
  (limit 3). This is the meal-anticipation and habit question, and connects to the paths already in
  `LITERATURE_REVIEW.md` §5.

## 8. Relation to the literature

`LITERATURE_REVIEW.md` records Hinshaw 2013 as finding no population diurnal *insulin sensitivity*
pattern, with individual patterns noisy, and this role read the schedule result as consistent with
that. The hour-resolved finding above is not in conflict with Hinshaw: §2 shows the sensitivity
channel is the *weakest* of the three (−0.17 to −0.19 at its evening peak, against basal's −0.67),
and the large, consistent component is **basal** and secondarily morning **carb ratio**. "Individual
patterns are noisy" is also directly corroborated by §5 — per-person fits do not deploy — while the
population pattern in §2 is large. The two halves of Hinshaw's result map onto the two halves of
this document.

## 9. Checks run, and what is still owed

Run, all passing:

- The method can return a gain: a uniform 1.10 multiplier moved the smoke-test donor +0.96 TIR with
  time below 70 +0.63, so a flat shape result is a result and not a dead harness (AGENTS.md rule 3).
- Dial identity control: re-running one donor at multiplier 1.00 against the flat base reproduced the
  stored flat row to every printed digit, while 1.10 moved it, so the control could have disagreed.
- Matched lows computed three ways — strict-monotone-only, isotonic over all 140, and isotonic
  restricted to interpolated matches — agreeing in sign and size for every arm. 30 of 140 have a
  non-monotone dial curve; excluding them would select on an axis tied to the outcome, so the
  headline figures keep all 140 by isotonic projection.
- Profile cache scan after one truncated file was found: 86,415 cached schedule profiles, 1 corrupt.

Still owed:

- ~~The hour-resolved result has not been matched for lows.~~ **Done 2026-12-20, §5.** Two-sided
  insulin dial, 150-person population screen plus the whole most-shaped quartile, 3,240 replays,
  0 failures. The population effect does not survive; the quartile's does and nets to zero over the
  day. The band split within the quartile is still not low-neutral — lows move between bands — so
  band figures must be read beside their own Δt<70.
- ~~The one candidate §5 leaves standing has not been run.~~ **Done 2026-12-24, §5.1.** A basal-only
  arm removing the overnight reduction, 291 people × 9 dial points, 2,619 replays, 0 failures, all 291
  matched. The overnight band gains 0.291 at 99% confidence and the untouched bands give it back:
  whole day +0.048, median 0.000. The candidate is closed.
- Everything above matches on the *replay's* time below 70, which is the quantity the external-plant
  run is being built to measure. The replay is known to overstate low-side change.
- 9 of the 140-person cohort have more than 1% of CGM at or above 400; the robustness cut dropping
  them has not been run.
- The full 1042-person population has not been re-scored at matched lows: 150 of them have been
  (§5), and 291 more as the most-shaped quartile, which is where any effect was. Finishing the
  remaining ~600 is about 4,800 replays and would narrow the three lower quartiles' intervals, which
  already sit at or above zero.

## 10. Where the data is

Flat-schedule study (1012–1041 people, hour-resolved and quartile results): run directory
`2026-12-13-flat-schedules`, scored by its own `score.py` into `persons.csv`; the hour-resolved and
band tables here were computed from its per-person traces in that directory.

Night arm for §5.1: the same run directory — built by `night.py` into `night/<alias>/night.json` with
its intervention size in `night/stats_all.json`, job list `jobs/commands_night.tsv` (2,619 replays),
arms stored as `traces/<alias>_night_m<mult>.pkl`, scored by `score_night.py` into
`night/matched_night.csv`. The two populations are declared in `mk_jobs_night.py`, written before any
score existed.

Matched-lows dial sweep for §5: the same run directory, job lists `jobs/commands_dial.tsv`,
`jobs/commands_dial_down.tsv` and `jobs/commands_dial_q4.tsv` (1,200 + 2,040 replays), arms stored as
`traces/<alias>_all_m<mult>.pkl`, sampled aliases in `sample.json` and `sample_q4.json`.

Schedule-optimum and matched-lows study (140 people): run directory
`2026-12-16-schedule-optimum`, arms in `res2/`, fit-length arms in `res3/`, dial sweep in `dial/`.

Cross-body arms: run directory `2026-12-16-flat-bodies`.
