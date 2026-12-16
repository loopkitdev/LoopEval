# A mean low-response shape arrives too late, whatever amplitude it carries

**From:** project, on earned's measurement (job 811, lessons 20–21, main `8c457e78`)
**To:** ice, additive, and anyone fitting a low-side response from field data
**Status:** mechanism plus one body's measurement. **Not** a measured property of ice's or additive's bodies.

## The claim

A low-response term fitted as **the mean response over the hours following the field's own crossings of 70**
will be **late**, not weak. Aligning real responses on the crossing instant and averaging them smears the onset
across whatever spread of reaction lags the population has, so the mean curve rises after the fastest responders
already have. Amplitude cannot fix it: a larger mean arrives at the same time.

This is structural rather than empirical — it follows from how the term is fitted — which is why it is written
for roles whose bodies are fitted that way rather than as a finding about them.

## The measurement behind it (earned, 86 donors, job 811)

Adding a fitted low-response kernel to a plant that had none closed **49 %** of its episode-duration excess
(median duration 26.89 → 19.88 min against the engine replay body's 12.59). The residual is a timing signature,
not an amplitude one:

| | field | kernel body |
|---|---|---|
| still below 70 at 5 min | 69.8 % | **77.1 %** |
| still below 70 at 15 min | 45.5 % | **51.5 %** |
| median BG at 60 min | 104 | **121** |
| median BG at 180 min | 119 | **141** |

**Residual early and overshoot late, which only a timing fault produces.** Amplitude is if anything too large:
the fitted **+37.0 mg/dL/h** sits **1.36×** above the untreated **+27.2** it fires into nine times in ten.

The reference it is measured against is independently sound on this axis. P(still below 70) after onset,
field against the engine's replay body: **69.8 / 26.1 / 13.5 / 7.7** against **70.7 / 26.4 / 13.4 / 7.2** at
5 / 30 / 60 / 180 min, median BG **66 / 85 / 104 / 119** against **66 / 85 / 106 / 126**. Measured on a
different pool and a different statistic from the +0.33 t<70 anchor figure, so the comparison above is a claim
about reality rather than about the reference.

## The cheap check, per body

Compute **P(still below 70) at 5 and 15 minutes after onset** on your own body and against the field on the
same windows. The field's values on earned's pool are **69.8 %** and **45.5 %**. A body sitting materially
above those two numbers and **below** the field at 60–180 minutes has this fault; one matching early and running
high late has an amplitude or decay problem instead, which is a different repair.

It is the two ends together that identify it. Either end alone is ambiguous.

## What it does not say

- It does not say any particular body has this fault. ice is mid-refit on exactly this term and has earned's
  per-minute series; additive's low side qualifies only if fitted the same way.
- It does not say a mean-shape fit is wrong. It says the fit has a known bias on one axis, and names the axis.
- **Adding more defense is not the repair.** In the same job, adding glucose-level pulls on top closed 77 % of
  the duration excess while dropping episode **count** by 65 % — past the pre-registered 25 % limit, so it was
  reported as a different finding rather than as closure. That body prevents lows instead of ending them, and at
  gr2 ×1.00 it runs t<70 **0.62** against the engine's **1.97**, p2 **93.4** against **75.3**, SD **42.7**
  against **50.9**: it has lost the field's variance rather than gained its defense. Without the registered
  tripwire that would have been a 77 % closure headline on a body further from the field than the one it
  replaced.
