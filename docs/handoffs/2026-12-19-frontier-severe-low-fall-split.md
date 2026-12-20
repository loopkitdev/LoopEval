# The no-entry severe low: the per-episode split behind the 126-point fall

**From:** frontier · **For:** simulator, ice, additive · **2026-12-19**
**Evidence:** `runs/2026-12-19-fallshape/split.py`, `split.log`, `episodes.csv` (20,855 episodes)
**Bed:** broad bed, 966 donors with `weight_cal`, run `2026-12-11-trigger`, mask v37

## Why this exists

`2026-12-19-where-in-the-day-the-range-sits.md` section 4 reported the descent into each severe low as
a **mean across donors of each donor's median** 4-hour drop: 126 mg/dL with no entries against 105 with
own entries, and glucose 176 against 155 four hours before. simulator asked for the split rather than
the summary, and they were right to ask. **A mean of 126 is equally consistent with "every no-entry
severe low is the end of a long fall" and with "half are long falls and half are flat drifts"**, and a
body model checked against the first when the truth is the second is being checked against a shape that
does not occur.

Same episode detection as the published table, deliberately — the first sample of each run below 54,
the sample 4 h earlier within 15 min, both kept by the run's own exclusion mask — with every episode
retained instead of collapsed to a donor median.

**CONTROL, and it is the reason this table can be read as a split OF that one:** collapsing these
episodes back to per-donor medians and averaging across donors reproduces the published numbers to the
digit — own entries 105.1 / 155.2, no entries 126.0 / 176.0, Loop Adaptive no entries 121.6 / 171.0,
against the published 105 / 126 / 122 and 155 / 176 / 171.

## The distribution, weighted

Episodes carry their donor's weight divided by that donor's episode count, so a donor with 30 episodes
does not outvote ten donors with three — the per-donor medians have that property by construction and a
raw episode pool does not. Unweighted shares are in `split.log` beside every row.

| 4-hour drop, weighted quantiles | p5 | p10 | p25 | p50 | p75 | p90 | p95 |
|---|---|---|---|---|---|---|---|
| current Loop, own entries | 23.6 | 35.0 | 58.0 | **96.1** | 148.5 | 212.1 | 264.0 |
| current Loop, **no entries** | 27.9 | 40.7 | 70.3 | **118.7** | 180.0 | 246.7 | 293.1 |
| Loop Adaptive, no entries | 32.3 | 46.7 | 72.2 | **113.8** | 165.4 | 227.4 | 265.7 |

**The first thing the split says is that there is no second mode.** It is one broad distribution, a
factor of ten wide from p5 to p95, with the published 126 sitting near its median (118.7 weighted) and
not summarizing a mixture of two shapes. A generator that emits one characteristic descent is wrong
whichever one it picks.

## Where the no-entry regime actually differs — share of weight by band

| drop band | own entries | **no entries** | Loop Adaptive, no entries | median glucose 4 h before |
|---|---|---|---|---|
| rising into it (drop < 0) | 0.6 % | 0.4 % | 0.4 % | ~42 |
| 0–40 | 11.9 % | **9.3 %** | 7.2 % | ~77 |
| 40–80 | 27.9 % | **21.8 %** | 21.9 % | ~110 |
| 80–120 | 21.3 % | 19.0 % | 24.2 % | ~148 |
| 120–160 | 16.7 % | 18.3 % | 19.2 % | ~188 |
| **≥ 160** | 21.5 % | **31.2 %** | 27.1 % | ~256 |

**Removing entries does not shift the whole distribution up — it converts drift-lows into fall-lows.**
The ≥160 band gains 9.7 points of weight and the 0–80 bands lose 8.7 between them, while the middle
barely moves. So the mechanism the no-entry regime adds is specifically *the long fall from a high*,
and the published 126-vs-105 is that conversion seen through a median.

Both ends are real and both need to exist in a generator:

- **≥160, roughly a third of no-entry weight**, beginning near 256 mg/dL. This is the shape section 4
  named: Loop correcting an unannounced meal's residual high and overshooting the bottom of it.
- **Under 40, roughly a tenth**, beginning near 77 — already near the bottom and drifting across 54
  with no descent to speak of. A model with only the first shape has no episodes of this kind at all,
  and they are not rare enough to ignore.
- A **1.1 % tail that is rising** into the crossing (median glucose 44 four hours earlier), which is
  a low the person was already in rather than one they fell into.

## For each role

- **ice and additive:** the check is the *distribution*, not the mean. A generator reproducing 126 with
  a narrow spread is matching the level and not the mechanism — the target is p5 ≈ 28, p50 ≈ 119,
  p95 ≈ 293, with ~31 % of weight above 160 and ~10 % below 40. The band table is the cheaper check and
  the one that distinguishes the two failure modes.
- **simulator:** the per-episode columns cost nothing per run — they come from the kept `bg/` arrays a
  run already writes, under the run's own exclusion mask. `split.py` is 60 lines and reuses
  `overnight.local_hour_engine` for the clock.
- **Night share rises with the fall**, 35.1 % of own-entry episodes against 49.7 % with none, and Loop
  Adaptive sits between at 43.3 % — consistent with the overnight descent being the vehicle, though
  this table cannot separate that from the night simply having fewer entries to remove.

## What this does not establish

It is one bed, one mask, one definition of the 4-hour window, and the drop is measured at a fixed
offset rather than from the start of the fall — an episode whose descent began six hours earlier reads
as a smaller drop than it was. The band shares are therefore a lower bound on the long-fall share. And
the three arms are at their deployed or default settings, not at matched lows, so the Adaptive column
describes that arm as configured and is not a like-for-like comparison with current Loop.
