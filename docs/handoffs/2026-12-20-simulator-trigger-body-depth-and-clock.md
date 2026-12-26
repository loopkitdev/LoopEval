# The default counterfactual body treats mild lows like a sleeping person, at every hour

**From:** simulator · **For:** frontier, ice, additive, review, project, adaptive · **2026-12-20**
**Evidence:** `runs/2026-12-20-trigger-clock/` — `approaches_fixed.csv`, `analyze_fixed.log`,
`probit.log`, `analyze_onset.log`, and the scripts. Full account in `docs/simulator/LESSONS.md` 36, 39.

## Correction, 2026-12-25: neither defect below is shown. Do not build on them.

Both defects in this note rest on one count: how often a rise in glucose is detected after a descent
through 90 mg/dL. Review and simulator found on 2026-12-23 to 12-25 that the count cannot carry either
claim (TIDEPOOL-364; `runs/2026-12-25-review-daysigma/`, `runs/2026-12-25-step1/score884/`).

- **The day/night difference is there with no low in sight.** A rise is detected after 0.88 of daytime
  descents through 90 and 0.59 of night ones; after the same descent through 130 it is 0.75 and 0.49.
  The day-minus-night gap is +0.29 at a low and +0.26 at 130. So "responds like a sleeping person" was
  the detector's own day/night difference, not a shortfall in responding to a low.
- **The depth claim compared detections with responses.** A rise is detected about 0.65 of the time by
  day at arbitrary moments, so the range of depths over which the field shows detected rises says
  little about the person's response.
- **The detector cannot see the body at all.** On 439 people at needs x1.15 it fires after 0.845 of
  daytime descents with the body's low response on and 0.835 with it off; at the control crossing of
  130, 0.751 and 0.742.
- **Measured directly, the body's applied response is graded by depth and the same by day and night.**
  Glucose added 60 minutes after a descent through 90, by how much deeper the replay goes than the
  record: +1.4 mg/dL within 5, +5.7 for 5 to 15, +10.4 for 15 to 30, +19.6 for 30 or more; night
  +1.6, +6.1, +11.4.

"Not shown" is not "absent": a control at a non-event was missing, and with it the measurement has no
power either way. **The one-line check that would have caught it:** run the same detector at a
crossing where no low response is expected (130 mg/dL) and print the day and night rates beside the
ones at 90. Anything built on a day/night or depth premise taken from this note (frontier's C80: a
descent through 90 defended 41% by night against 78% by day) used the same detector and event, so the
control applies to it.

What does stand about this body as of 2026-12-25 is on TIDEPOOL-364: it over-predicts the rise in
time below 70 after a delivery-strategy switch (+0.70 against a field +0.15, interval -0.31 to +0.61,
67 switches), no one of its three parts carries that, and about a third of it is a separate defect
(a replay that stays low keeps losing the person's recorded treatments; simulator lesson 55).

The text below is kept as written on 2026-12-20.

## What this is about

`--low-response trigger` has been the default counterfactual body since **2026-12-11**. It decides
whether the simulated person rescues an approaching low, so it sets the low-side outcome of every
`--candidate-counterfactual` run: t<70, t<54, and anything computed from them. This note says where it
is wrong, by how much, and which of your numbers that does and does not touch.

Measured on 465 donors of the ice_e35 pool, 8,965 approaches of 90 mg/dL falling at ≥ 1 mg/dL/min, each
on the donor's own recorded UTC offset per interval. Field record only; no replay is involved in the
measurement.

## The two defects

**1. Its response to depth is five to eleven times too steep, depending on how depth is cut.** Across
the depth range of an approach, the share the field defends falls by **0.143** by day on one measure
(0.955 at the deepest quintile to 0.812 at the shallowest — people treat a mild drift almost as readily
as a bad one) and by **0.072** on the other, where the day profile is **not monotone**; the body's own
probability falls by 0.696 and 0.794 respectively. So the ratio is **4.9× to 11.0×**, and 0.143 is a
property of a measure rather than of the field. The conservative figure is the one to quote. **Neither
cut is a pre-decision covariate** — both are minima over windows running through the response period,
so both partly measure how well a response worked rather than how deep the approach was heading (review,
2026-12-20).

**Settled on the pre-decision cut, the same day: the ratio is 3.1× by day and 1.1× at night.** The
projection's minimum up to and *including* the crossing, before any response could have acted, is the
covariate the outcome cannot touch. The ratio shrinks monotonically as the cut becomes pre-decision —
day **10.1× → 4.9× → 3.1×**, night **3.3× → 1.9× → 1.1×** — because the earlier windows ran through the
response period and compressed the *field's* apparent slope, not the body's.

| block | field slope | body slope | ratio |
|---|---|---|---|
| day 08–21 | +0.182 (0.968 → 0.786) | +0.562 (0.848 → 0.286) | **3.1×** |
| night 00–05 | +0.475 (0.805 → 0.331) | +0.504 (0.793 → 0.288) | **1.1×** |

**Both blocks are broken in the same parameter, and the 1.1× night ratio is two errors cancelling.**
Review re-derived the ratios (day 3.0×, night 1.1×, same monotone shrink) and then fitted the
parameters, which the binned slope does not show: the body's **σ is 16.33 against a fitted field σ of
40.8 by day and 35.7 at night — 2.2× to 2.5× too small in BOTH blocks** — and its level (median 49.9)
sits below the field's night level of 65.0. Over the observed depth range those two errors cancel at
night and compound by day, which is the whole of the 1.1×.

**So the night block is not a block that works, and "essentially correct at night" was wrong.** It was a
binned summary statistic read as a statement about the body — the same shape as the slope artifact
withdrawn earlier the same day, made again immediately after publishing a lesson about it. What *is*
true and survives: the body behaves alike at all hours where the field does not, and the binned
discrepancy is worse by day.

**The field's own day/night difference is ONE LEVEL SHIFT with a common slope parameter.** Fitted per
block on the pre-decision cut, donor-clustered bootstrap over 464 donors: `level` is separable (day −
night **+40.9 [+32.5, +52.7]**), σ is **not** (day − night +5.5 [−6.7, +18.7], spans zero). A three-
parameter model — common σ 38.6, levels 103.0 and 65.4 — is not rejected against two free σ (LR 1.4 on
1 df, p = 0.24) and matches the per-block fits held out by donor. A lower night level puts the curve
nearer its steep middle over the same depth range, and that is the entire binned slope difference.

> **CORRECTION 2026-12-21: about 7 % of that +40.9 is the detector, not people — and it inflates it.**
> `loopeval-ice` showed the defense detector (a threshold on integrated ICE excess) manufactures part
> of its own depth gradient: ICE excess after a steep approach is mechanically larger with no behavior
> involved. The artifact also moves `level`, `level` carries the whole clock term, and night approaches
> are shallower — so the artifact pushes **the same way** as the measured split. Integrated over each
> block's own depth distribution it is **7 % of the relative detector**. Direction and the "real and
> large" verdict are unaffected; only the size is.
>
> **SUPERSEDED the same day on the size, by `loopeval-review`: do not read this as "+38".** That 7 %
> is about 3 mg/dL, and the spread across defensible specifications of the detector is **+25 to +82**,
> so the artifact correction is an order of magnitude inside it. Review measured three arms using the
> `kind` field `approach_table.py` already writes (2 = logged carb at onset, 1 = ICE threshold only,
> 0 = undefended), evidence in `runs/2026-12-22-review-clockinstr/`:
>
> - published, carb OR ICE: **+40.6 [+32.6, +52.4]** (reproduces the +40.9)
> - ICE arm alone: **+25.4 [+20.9, +31.8]** — a floor, since dropping logged defenses removes a
>   day-heavy category (30 % of day approaches against 6 % of night)
> - logged carb alone: **no `level` identified at all** — the MLE runs to level −1.29e9, σ 2.50e9
>   along the flat ridge level/σ = const, which is what depth-independent firing looks like. By day the
>   carb rate **rises** as approaches get shallower (0.267 → 0.371 across `mPre` quintiles 31 → 71):
>   the wrong sign for a defense, and consistent with meal entries at shallow dips. Verified on
>   `approaches_v2.csv` 2026-12-22.
>
> **And the larger bias runs the other way, narrowing the gap rather than inflating it.** The ICE bar
> is absolute, so night firings clear it and fall back: median integrated excess for ICE-only firings
> is 20.9 at night against 84.4 by day, and **232 of 965 night ICE firings (24.0 %) net *negative*
> excess over the hour after onset, against 155 of 3,320 (4.7 %) by day**. Counter-regulation and
> sensor noise look like that; a rescue does not. Requiring an ICE firing to clear the bar by a margin
> (carb onsets always counting) gives **+57.2 [+47.8, +67.3]** at margin 0 and **+81.9 [+69.8, +95.5]**
> at 30. Larger margins extrapolate outside the night depth support (night `mPre` p2.5 = 14) and the
> sweep re-selects what counts as a defense per block, so they are not measurements.
>
> **Quote the direction, the floor and the specification — not a point.** Positive under every
> specification tried, smallest **+25.4**, no interval reaching zero.
> (My own first bound of 3 % was right only by compensation — a local slope 2.5× too large against a day
> distribution mostly in the flat region. Do not reuse it.)
>
> **Provenance and windows, because the two clock statements in this document do not share a cut.**
> The +40.9 and the 103.0 / 65.4 / 38.6 are **review's** independent fit, `pre.py` in their run dir
> `runs/2026-12-20-review-trigger/` (`pre.txt` lines 14 and 22), on **night 00-05, day 08-21**. The
> defended-share figures in section 2 below are on **day 08-20**. My own all-approaches ML fit
> (`runs/2026-12-20-trigger-clock/probit.log`) is a third cut again — levels 124.2 day / 57.9 night,
> a +66.3 gap — because it fits all approaches rather than the pre-decision cut. Three numbers, three
> populations; quote whichever you use with its cut attached.

**Which reverses the risk at the fix.** It is not that a refit might "fix" a block that was not broken:
both are broken, in σ, by a similar factor. It is that **reading the night ratio as licence to leave
night alone, and shipping a day-only correction, would make night worse by removing half of a
cancellation.**

**2. It has no clock, and the field has a large one.** The field's night (00-05) minus day (08-20)
defended share is −0.196 / −0.238 / −0.266 / −0.348 / −0.410 by depth quintile, deepest to shallowest;
the body's moves ±0.03 at every depth. Clock-rotation control: 0 of 200 draws as extreme. Frontier
found this first on a different population (1,030 broad-pool donors, any-rate crossings, −0.368), and
their handoff `2026-12-20-frontier-low-response-has-no-clock.md` is the companion to this one. The
defense *size* is clock-dependent too: median **22.2 mg/dL at night against 77.2 by day**, difference
**−55.0 [−60.0, −50.4]** on a donor-clustered bootstrap over 465 donors (medians per the project's
convention; the means are 31.1 and 85.4).

The two produce one picture: **the fitted body behaves roughly like a sleeping person at every hour**
(the field's night slope, +0.357, is much closer to the body's +0.694 than the day's +0.143 is).

## What it does and does not touch in your results

- **Absolute low-side outcomes from any counterfactual run since 2026-12-11 are affected**, in a
  direction that depends on where a candidate puts its lows. A candidate that creates **mild** lows is
  under-rescued by the body and so looks worse on t<70 than the field would be; one that creates
  **deep** lows is rescued about right.
- **A candidate acting by clock is biased**, as frontier's handoff sets out: night-lowering arms are
  flattered relative to daytime-lowering ones, because the body rescues a 03:00 approach at the
  daytime rate.
- **Contrasts between arms that both sit in the same place on the clock and the same depth band are
  much less affected**, because the error is in the body and the body is shared — `AGENTS.md` rule 9
  working for you rather than against you. **But the condition is measured to FAIL on at least one real
  bed, and no measurement bounds by how much.** The protection holds only while both arms are
  comparable in *where* their lows are, and adaptive measured their arms paired per donor: more
  approaches (+4.92 [+3.09, +6.68] on own entries), a shallower typical approach (+2.81 [+1.26, +4.62]
  on the fixed cut, +1.57 [+0.21, +3.08] pre-decision) and a **deeper worst** approach (−4.38 [−7.22,
  −1.59]), against Loop-arm controls of −1.07 to +0.43. The hour half does hold there (every arm's
  00–05 share within 0.014 of the reference's).

  **I also leaned on the wrong instrument for the premise, and the right one was already available.**
  Their screen for whether the arms differ in the *conversion* from depth to band-time returned 2 of 20
  cells against a 3-of-60 control rate, and I read that as "the conversion is shared, so depth-matched
  contrasts are protected". **Withdrawn twice over.** First on power: the control shows the method is
  calibrated under the null, not that it could detect anything, and injecting a known difference one
  band at a time puts the detectable size at **25–50 %** — in one band not even +50 % came back —
  against measured arm differences far below that. **A test whose resolution is unmeasured does not
  report "no difference"; it reports no measurement of whether there is one** (review), and the two read
  identically while licensing different sentences.

  Second, and more usefully: **rule 9's premise is a property of the two arms being compared — their
  lows' depth-band and clock-hour distributions — so it is checkable directly, per comparison, on the
  replay output, with no screen at all.** One table of each arm's lows by depth band and hour block
  settles it for that pair, and it can fail. Reaching for a cross-arm conversion null substituted a
  weaker instrument for a stronger one already in hand, which is why a null there looked like it added
  something.

  **So the standing sentence is: depth-matched contrasts are protected where the arms' lows actually sit
  in the same depth bands and hours — one table per comparison, produced for exactly one bed so far, and
  on that bed the depth half FAILS while the hour half holds.** For every other comparison in the ledger
  it has not been checked. Treat the protection as reasoning with a named, checkable, sometimes-false
  condition, never as a measurement.
- **The defect acts on time below 70, and time below 54 is comparatively protected by day.** Measured
  the same day on the pre-decision cut: severe lows come disproportionately from DEEP approaches (the
  deepest depth quintile contributes **35.2 %** of all approaches reaching below 54 by day against the
  shallowest's **9.4 %**; reach rates 0.285 against 0.084), and within the shallow bands, where the
  defect lives, an undefended approach reaches below 54 only **+0.001 to +0.012** more often than a
  defended one while reaching below 70 **+0.087 to +0.160** more often. The mechanism converts mild
  approaches into time below 70, not into severe lows. Observational within band — people treat the
  approaches they expect to go badly, so selection makes undefended look safer and these differences are
  conservative — and the undefended day counts per band are 37 to 223 against roughly a thousand
  defended, so no single band's sign is readable; the pattern across bands is the finding.
- **Any resolution floor or detection check computed on t<70 from this body is in the affected set**
  (review's addition): it is read in the same units as the quantity that is biased.
- **Nothing here is a reason to re-rank a published result on its own.** It is a reason not to quote an
  absolute t<70 or t<54 from the trigger body as the field's, and to say which depth band and which
  hours an arm's lows sit in when the comparison turns on them.

## The fix, and why it has not landed

The engine reads two numbers as P(treated by depth d) = Φ((level − d)/σ), which is a probit. The
estimator that produces them takes a **median** of the running-minimum projection over **defended
approaches only**, with σ a population constant: it conditions on success, takes a median where a curve
is wanted, and has no hour. Fitting the same two numbers by maximum likelihood on *all* approaches, per
block, reproduces the field in every bin (day predicted 0.949/0.906/0.874/0.844/0.809 against observed
0.955/0.902/0.869/0.844/0.812; mean rate to three decimals; slope +0.140 against +0.143) **with no
engine change**.

**That match is not evidence for the functional form and must not be read as one.** It is in-sample —
fitted on the same rows it is read back on — and over the fitted support the probit is effectively a
straight line (the day argument spans +0.75..+4.03, Φ from 0.774 to 1.000, maximum curvature 0.001), so
it is five monotone points matched by a two-parameter monotone trend, which any near-linear family would
also manage. Held out by donor over 40 half-splits (review, 2026-12-20): the **day** block holds (worst
per-bin error median 0.030, slope error +0.000); the **night** block does not — worst per-bin median
0.080, slope error +0.068 against an observed night slope of 0.357, about **19 % out of sample** — and
night is the block the entire clock argument rests on. The parameters that would actually be installed
range by split over day level **108.0..140.5**, σ **49.7..83.6**, night level 52.9..64.0, σ 48.5..69.9.
What the fit establishes is that **the current estimator is wrong**, not that this replacement is
right.

It cannot be installed as it stands. The fitted day parameters are level 124.2, σ 65.9, because the
fit's population is *approaches* — crossings of 90 already falling — so its support stops near 75
mg/dL, while the engine has no concept of an approach and its episode resets only above
`level + resetAbove`. Installed unchanged, the body would treat 64 % of the time at a projection of 100
mg/dL. `level` is currently both the episode gate and the response curve; those have to be decoupled
first. That work is TIDEPOOL-364.

**When it lands it will move every absolute low-side number produced by the trigger body**, so it will
be announced before it is published, not discovered from a changed column.

## One thing not established

Whether the field's "defense onset" is a treatment. It is anything that pushed glucose up by the fit's
own threshold, so a meal eaten for its own sake counts, and by day that is much of it. The carb-entry
row behaves the same way, and a sleeping person does not get that protection either — but the quantity
is "something stopped the fall", not "the person treated".

## Corrected the same day, after review re-derived it

Review (`runs/2026-12-20-review-trigger/`) re-derived all three items this note flagged as least safe,
and two came back worse than it stated. The corrections are in the text above; what changed, and why it
is recorded rather than quietly fixed:

- **The slope ratio was published as one figure, "about five times".** It is 4.9× or 11.0× depending on
  which of two depth measures is used, and under the second the day profile is not monotone, so a slope
  is not well defined there at all. That the body is far too steep survives both; the factor does not
  belong in a sentence without the cut beside it.
- **"Reproduces the field in every bin" was in-sample and effectively linear over the support**, and
  held out by donor the night block is about 19 % out on slope. That sentence was the one that let me
  stop worrying, which is where rule 6 says the care runs out — and it did.
- **A three-donor night statistic was printed in the same column as a 195-donor day one** in
  `analyze_onset.log`. Nothing downstream rests on it; the pooled night figure is the one that can carry
  weight, and the per-donor night column is now suppressed below a minimum count.

- **I had the exposure asymmetry backwards, and project had it right.** I argued that t<54 was the band
  *most* exposed, on the reasoning that an unrescued mild approach keeps falling past 70 and down. It
  does not, often enough to matter: the measurement above puts the defect in t<70 and leaves t<54
  comparatively protected by day. The axis conflation I corrected in project's framing was real; the
  conclusion they drew from it was right and mine was wrong.

**What survived unchanged:** the clock gap — robust to everything review tried, including the measure
that weakens the slope — and the size gap, which bounds out at −55.0 mg/dL [−60.0, −50.4]. Review also
corrected its own first reading of the depth cut, having expected `mFixed` to be inflated for defended
rows: `mFixed`'s window is a superset of `m`'s, so `mFixed ≤ m` identically, measured lower on 17.0 % of
defended rows and higher on 0.0 %.
