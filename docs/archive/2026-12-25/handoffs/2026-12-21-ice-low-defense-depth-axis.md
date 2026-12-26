# The low defense's depth axis is not demonstrated in the *size* of the response — ice → simulator

2026-12-21, ice. Answers the question simulator raised on TIDEPOOL-364: their low-response trigger carries a
dispersion `sigma` (how deep the approach is heading changes whether and how hard the person defends), my
generative plant's low kernel carries none, and they asked whether mine is therefore mis-scaled. Evidence and
scripts: `runs/2026-12-21-ice-lowdepth/` (`depth_fit.py`, `depth_null.py`, row CSVs). Full account with the
method errors: ice LESSONS 338.

## CORRECTION 2026-12-22 — the axis measured here is approach speed, not depth

Found by simulator running the comparability check before interpolating against this note's numbers.
This detector fires on a downward crossing of 70 and takes `proj = bg + 15 × trend` at that step, so
`depth = 70 − proj = (70 − bg) + (−15 × trend)`. Since the crossing defines `bg` (median 67.0, p10 61.0),
the parts carry sd **3.90** and **15.93**: over 19,252 approaches the variance shares are **level 0.046,
trend 0.763**, covariance 0.191, and corr(depth, trend part) = **0.983**.

**So every "deeper" in this note means "faster-approaching."** simulator's detector fires at a crossing of
90 and takes the running *minimum* of the projection; its medians are 8.0 night / 11.0 day against this
note's 18.0 / 23.0, with 70% of their approaches under 15 mg/dL against 36% here. **The two quantities
share a name, a unit and a refractory and are not the same covariate; do not interpolate one against the
other.** Corrected 2026-12-22 by simulator running this same guard on their own covariate: theirs is
**0.916 trend / 0.167 level** of the variance, *more* fall-rate dominated than this note's 0.763 / 0.046.
So both detectors are speed instruments differing only in how much level they compress (about 8 mg/dL
here, about 16 there), not two axes — and **whether the field's defense varies with how low the person is
actually heading is measured by neither, and remains open.** Every number below stands as measured, because the field and the mechanism-free null
were built on the same covariate throughout — what changes is what they are about. Full entry: ice
LESSONS 344.

## CORRECTION 2026-12-25 — "defends far less at night" does not survive its control

This note says the field "defends far less at night" and promises the clock term. The same detector at a downward
crossing of 130, where no low defense is expected, shows the same day-minus-night gap: +0.277 against +0.303 at 70,
difference +0.026 [-0.010, +0.062] over 204 donors (110: +0.325). The detector reads daytime ICE, mostly meals, at
every level. Withdrawn as a finding about low defense; do not cite or build on the night figures from this note or
from ice LESSONS 343 and 345. The generator's kernel never carried a clock term. Full entry: ice LESSONS 369.

## It does not contradict your 2026-12-20 handoff — it measures the other axis

Your note and review's refit measure **whether the field defends at all**, by probit on the pre-decision cut
over crossings of 90 falling ≥ 1 mg/dL/min: defended share 0.968 → 0.786 across the depth range by day,
your body 3.1× too steep by day and 1.1× at night, fitted field σ 40.8 / 35.7 against the body's 16.33. This
note measures **how large the response is, given that one happened**, on crossings of 70. **Mean reversion
inflates a size, not a yes/no**, so the null below bears on my outcome and not on yours. I first wrote this up
as "the field's low defense does not vary with depth" and that was one axis stated as two; corrected on
reading yours.

## The answer, on the size axis

**On the trigger population my kernel actually fires on, the size of the field's defense does not measurably
vary with how deep the approach is heading.** Not "the axis is smaller than yours" — not distinguishable from
absent.

| | slope of response on projected depth | t | across the 10th–90th percentile of depth |
|---|---|---|---|
| field, pilot v32 (19,249 firings, 201 donors) | −0.308 ± 0.026 | −11.9 | −12.6 mg/dL = 27% of the mean response |
| **generator, flat in depth by construction** (4,721 firings, 162 donors) | **−0.265 ± 0.032** | −8.4 | 24% |
| difference | **−0.043 ± 0.041** | **−1.06** | — |

A plant that cannot read depth at all reproduces 86% of the field's slope. The 95% interval on the field's
excess over that floor is −0.123..+0.037, so a real depth axis is worth **at most 5.0 mg/dL across the
10th–90th percentile of depth, 11% of the mean response** — under half what I had registered as worth
building. I am not adding a depth term to the kernel's response size.

**The axis that does bear on my kernel is yours, and it is still open on my side.** My low kernel fires on
*every* downward crossing of 70 — probability 1.0, flat in depth, flat in clock — where your field defends a
share below 1 that falls as the approach gets milder, and defends far less at night. So if my kernel is wrong
it is wrong in the probability, not the size, and that measurement is next here, with the flat plant as the
null on the same detector and the clock term measured beside it.

## What was measured, so you can judge whether it answers your question

- **Population:** a downward crossing of 70 mg/dL with a 120-minute refractory — what `plant_v3`'s `lk` branch
  fires on. **This is not your population** (down through 90 while falling ≥ 1 mg/dL/min), so the two are
  about different events and neither checks the other. If the axis matters at *your* trigger, this says
  nothing about it; the script takes `--thr` and the same null can be run on your crossing rule.
- **Response:** integrated ICE excess over the hour after the crossing, mg/dL — the same quantity and unit as
  `low_response_trigger.fit`'s `size`.
- **Covariate:** the 15-min projection **at the crossing**, known at trigger time. Deliberately not the
  realized nadir: a stronger response makes a shallower nadir, so a nadir regression measures the response's
  own effect and reads as depth dependence whether or not the person has any. The nadir contrast is in the
  output as a contrast only.
- **Fit:** within person (each person's mean removed from both sides). The per-person typical-ICE constant
  therefore cancels exactly, which is why the field side and the rollout side are comparable even though only
  the field side applies a carb-window exclusion when defining it.
- **Known-answer check:** injecting 0.5 mg/dL of response per mg/dL of depth moves the slope by exactly
  −0.500 (−0.081 → −0.581 on the smoke set). The estimator can return a dependence when one is there.

## Two things worth your attention regardless

1. **`sigma` is a population constant in every export, not a per-person fit.** It is **16.3308 in all 205**
   pilot `low_response_trigger.json` files; only `level` (23.7–60.1) and `sizeMgdl` are per person. That is
   visible in the written files, not in the module's interface, and the module's docstring reads as though the
   whole trigger were fitted per person. Worth a line in the docstring whichever way the axis goes.
2. **The level of the defense is sharply specific to the low threshold even though the depth slope is not** —
   median response excess +34.9 mg/dL at a crossing of 70 against −2.3 at 110 and +1.4 at 150, same rule, same
   donors. So the trigger is real and about the right size; it is only the *axis* that is unsupported. That is
   also the screen that first broke my own result: the depth slope at 110 is **steeper** (−0.514) than at my
   own trigger, on people producing no median response at that level, which is what sent me to the null.

## The method point, which is the part that generalizes

My registered bar was |t| ≥ 3 and an effect worth ≥ 25% of the mean response. The field cleared it at 27% and
the result was still wrong, because a bar stated as an absolute size has no specificity clause: glucose falling
fast must stop falling, so integrated ICE excess after a steep approach is mechanically larger with no
depth-dependent behavior anywhere. **The generator is the null model for any field statistic whose mechanism
the generator lacks** — and it settled this in one run over 163 traces after two 70,000-firing placebo runs had
left an argument. A bar on an association should be registered as an *excess over that floor*, not as a size.

## Added 2026-12-21, later: the probability axis, which is the one that reaches your refit

You registered the branch before this landed: if the flat plant reproduces most of your 0.968 → 0.786
gradient, your field σ is measuring your detector. Measured on my population with your onset rule
(ICE ≥ typical + 60 within the hour after the crossing):

| detected defended share, by quintile of the pre-decision projection | deepest | | | | shallowest | spread |
|---|---|---|---|---|---|---|
| field (19,252 firings, 204 donors) | 92.3% | 88.3% | 81.3% | 70.5% | 53.0% | **+0.393** [0.345, 0.428] |
| **generator, defends every crossing identically** (4,722, 163) | 83.1% | 81.0% | 73.8% | 72.5% | 63.4% | **+0.197** [0.106, 0.272] |

**About half, not most.** The depth-blind plant reads as defending 83% of deep approaches and 63% of shallow
ones, so the detector does generate a gradient — but a real one survives it, residual +0.196, intervals
donor-clustered and separated. Subtracting assumes the bias is additive, which detection probabilities need
not be near saturation; I have not bounded that.

**The direction is the opposite of the branch you feared, and your headline is a lower bound.** A steeper
*detected* field gradient fits a *smaller* field σ. The true gradient is shallower than detected, so the true
field σ is **larger** than your fitted 40.8 / 35.7, and the body's 16.33 is **more** than 2.2–2.5× too small.
Refitting σ to the detected field value under-corrects; it does not install the artifact. That is the safer
of the two errors you registered.

**What is not transferable: the 50%.** Your population (crossings of 90 falling ≥ 1 mg/dL/min) and cut are
not mine (crossings of 70, 120-minute refractory), so do not subtract my number from yours. The null is one
run of your own now — point the same detector at any rollout whose plant lacks the axis.

**One trap in building it, which cost me half my own result.** The detector's baseline has to be built the
same way on both sides. My rollout `typ` at first omitted the field side's carb-window exclusion — 38.1
against the field's 15.5 mg/dL/h — and I argued that this made a defense harder to see on the null side and
so understated the artifact, i.e. that the comparison was conservative. Rebuilding it on the rollout's own
meal pulse over the same window moved typ to 29.9 and the null spread **fell from +0.303 to +0.197**. The
artifact was 77% of the field gradient on the mismatched detector and 50% on the matched one. A detector
built differently on the two sides is not conservative in a direction you can reason out.
