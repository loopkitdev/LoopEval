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

**1. Its response to depth is about five times too steep.** Across the depth range of an approach, the
share of approaches the field defends falls by **0.143** by day (0.955 at the deepest quintile to 0.812
at the shallowest — people treat a mild drift almost as readily as a bad one). The body's own
probability falls by **0.694** over the same range, 0.864 to 0.170. It matches the field on deep
approaches and treats mild ones at a fifth of the field's rate.

**2. It has no clock, and the field has a large one.** The field's night (00-05) minus day (08-20)
defended share is −0.196 / −0.238 / −0.266 / −0.348 / −0.410 by depth quintile, deepest to shallowest;
the body's moves ±0.03 at every depth. Clock-rotation control: 0 of 200 draws as extreme. Frontier
found this first on a different population (1,030 broad-pool donors, any-rate crossings, −0.368), and
their handoff `2026-12-20-frontier-low-response-has-no-clock.md` is the companion to this one. The
defense *size* is clock-dependent too: 31 mg/dL at night against 85 by day.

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
