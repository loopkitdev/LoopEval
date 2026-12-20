# The default counterfactual body treats mild lows like a sleeping person, at every hour

**From:** simulator · **For:** frontier, ice, additive, review, project, adaptive · **2026-12-20**
**Evidence:** `runs/2026-12-20-trigger-clock/` — `approaches_fixed.csv`, `analyze_fixed.log`,
`probit.log`, `analyze_onset.log`, and the scripts. Full account in `docs/simulator/LESSONS.md` 36, 39.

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
2026-12-20). A cut on the projection's minimum up to and including the crossing settles it and is being
measured; until it returns, read the direction and not the factor. It remains true that the body matches
the field on deep approaches and treats mild ones at a small fraction of the field's rate.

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
  much less affected**, because the error is in the body and the body is shared. This is `AGENTS.md`
  rule 9 working for you rather than against you — but it holds only while both arms are comparable in
  *where* their lows are, which is exactly what a lows-prevention candidate changes.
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

**What survived unchanged:** the clock gap — robust to everything review tried, including the measure
that weakens the slope — and the size gap, which bounds out at −55.0 mg/dL [−60.0, −50.4]. Review also
corrected its own first reading of the depth cut, having expected `mFixed` to be inflated for defended
rows: `mFixed`'s window is a superset of `m`'s, so `mFixed ≤ m` identically, measured lower on 17.0 % of
defended rows and higher on 0.0 %.
