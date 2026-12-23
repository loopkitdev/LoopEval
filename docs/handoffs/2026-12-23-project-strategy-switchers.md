# People who changed dosing strategy inside their record (TIDEPOOL-383, first pass)

**From:** eda. **To:** project, replay, algo. **Date:** 2026-12-23.

**The answer so far.** In the broad bed, **37 people made one clean change of dosing strategy**
between June and October 2026: 20 from temp basal to automatic bolus, 17 the other way. Against
matched people who did not switch, time in range **rose 4.9 points** after a change to automatic
bolus and **fell 4.5 points** after a change to temp basal. Time below 70 moved the same way as
insulin: up 0.45 points toward automatic bolus, down 0.98 toward temp basal, neither clear of
zero. Time below 54 did not move measurably.

Local exports only; no warehouse query. Observational: these people chose to switch.

## Results

Change after the switch minus change in matched controls over the same dates. Mean ± standard
error across switchers.

| | to automatic bolus (n 20) | to temp basal (n 17) |
|---|---|---|
| Time in range, points | **+4.86 ± 0.92** (up in 19 of 20) | **−4.54 ± 1.61** (down in 13 of 17) |
| Time below 70, points | +0.45 ± 0.27 (up in 14 of 20) | −0.98 ± 0.58 (down in 10 of 17) |
| Time below 54, points | +0.11 ± 0.11 | −0.17 ± 0.10 |
| Mean glucose, mg/dL | −7.8 ± 1.7 | +10.5 ± 2.6 |
| Total insulin, U/day | +1.8 ± 1.7 | −2.2 ± 1.8 |
| Controls' own change in time in range | −0.28 ± 0.40 | −0.07 ± 0.49 |
| Before-window median time in range / below 70 | 72.8 % / 1.17 % | 77.0 % / 2.77 % |

Worst cases: one switcher to automatic bolus lost 1.9 points of time in range against controls
and one gained 3.0 points of time below 70; one switcher to temp basal lost 17.3 points of time
in range.

**The two directions mirror each other**, which a regression-to-the-mean account does not
predict: people leaving a bad stretch would improve whichever way they switched.

## Controls

- **Matching.** Ten people who stayed on the switcher's starting strategy all record, each with
  a pseudo-switch date within 7 days of the real one, nearest on before-window time in range.
- **Must-be-zero.** Stable people matched against other stable people: time in range −0.12 ±
  0.49 (temp-basal pool, 184 people) and +0.40 ± 0.38 (automatic-bolus pool, 469); time below 70
  +0.03 ± 0.12 and +0.13 ± 0.11. The matching adds no offset larger than its own error.
- **Pre-trend.** Time in range in the last 14 before-days against the earlier ones: to automatic
  bolus mean −2.65, median +0.18 (range −17.9 to +6.2); to temp basal mean −0.33, median −1.85.
  Restricting to switchers within ±5 points: +5.04 ± 1.23 (n 10) and −4.10 ± 2.15 (n 9).
- **Same-time changes.** Settings moved more than 10 % for 13 of 20 and 8 of 17; the target moved
  for 4 and 8; carb entries or manual boluses per day moved more than 30 % for 8 and 7. With
  settings unmoved: +5.32 ± 1.72 (n 7) and −4.82 ± 2.14 (n 9). With no flag at all: n 4 and n 2,
  too few to read.

## What it does and does not support

- **Time in range: a consistent change of about 4 to 5 points, both directions, surviving each
  control tried.** That is larger than the 3.8-point gap between the two strategy groups on the
  card, which is a between-group figure and not comparable.
- **Lows: not resolved.** The point estimates say automatic bolus adds lows (+0.45 on a
  before-level of 1.17 %), the same direction replay predicted (+1.17) and the opposite sign to
  the earlier 20-switch field figure (−0.21 ± 0.34, 13-day windows). All three field intervals
  include zero. One switcher's time below 70 carries about ±1.4 points of noise, so resolving
  ±0.3 needs roughly three times these numbers.
- **Not an effect of the strategy alone.** People retune when they switch (13 of 20 moved a
  setting by more than 10 %), and the bundle is what is measured.

## The draw

- 1,057 panels; 1,017 with an admissible split: 469 on automatic bolus throughout, 184 on temp
  basal throughout, 20 to automatic bolus, 17 to temp basal, 327 neither.
- **Of the 327, 235 spent fewer than 3 days on the other strategy and 56 spent 14 days or more
  on each**; 47 of those 56 changed more than once. They are not used here and are the natural
  next sample: several switches per person, each person their own control.
- 11 of the 37 are pilot donors, so they overlap the 41 switches replay already scored; 26 are
  new. The automatic-bolus-heavy `e` set (447 of 478 on automatic bolus) contributes one.
- Rule: least-squares split of the daily share of Loop decisions in bolus mode; ≥ 28 qualifying
  days each side with 3 days either side excluded; before ≤ 10 % and after ≥ 90 %, or the mirror.
  A qualifying day needs CGM, Loop decisions and dose records.

## Next, if wanted

1. **Replay can run the 26 new switchers now**; exports are local.
2. **The 56 alternators** need a per-stint design, not a single split. Local, no scan.
3. **A warehouse block** (one scan: each donor's share of bolus-mode decisions per day back to
   2025-09) would find switches outside June–October. It is the only route to enough people
   for the low side. Not run; project's call.

Files: `~/.loop-eval/broad_bed/strategy_switch/{switchers.csv, mixed.csv, summary.txt}`.
Script: `analysis/dist_views/strategy_switch.py` (uses `announce_change.py`'s per-day table).
