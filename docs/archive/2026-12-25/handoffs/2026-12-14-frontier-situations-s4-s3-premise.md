# Situations S4 and S3: premise checks for a targeted fix

*Frontier, 2026-12-14, for loopeval and project. Situations track, docs/situations.md.*

**Data**
- Replay of rep_v33, own entries, ×1.00, current Loop (s1) and B. Jobs 756/757: 310 replays, engine 4899779c, per-step forecast
  inputs kept.
- Scripts: `runs/2026-12-14-s4/` (`s4.py`, `s4_report.py`, `s4_bound.py`, `s3.py`; outputs `s4.txt`, `s3.txt`, `s4_bound.csv`).
- Each result is given for s1, then B; they agree throughout.

**The bar** (GOALS.md second track): a clear win inside the situation, plus cohort non-inferiority. Neither situation passes its
premise check, so no candidate is registered.

## S4: carbs entered with no rise yet, IOB high

The definition is eda's: an entry ≥ 15 g, 45–150 min old, no rise of 15 mg/dL since, and IOB ≥ the person's own p75. It covers
3% of decisions and 141–142 of 155 donors.

**Replay reproduces the association.**
- Mantel-Haenszel RR, within person and 3-hour clock band:
  - below 70: 1.31 [1.17, 1.46] / 1.31 [1.16, 1.52];
  - below 54: 1.52 [1.23, 1.84] / 1.50 [1.21, 1.77].
- The field's figures are 1.38 / 1.62.

**The forecast leans on carbs not yet seen.**
- At S4 decisions:
  - median COB 28 g, IOB 5.1–5.3 U;
  - carb support (COB × ISF / CR) median 143 mg/dL, IQR 51–248;
  - eventual BG median 99–104, near target (108);
  - without the carb support it would be −68 to −75.
- On 36–42% of S4 decisions, Loop's eventual BG is above target only because of the unseen carbs.

**The dose does not follow it into the lows.**
- **Automatic insulin above scheduled basal, next 30 min:** +0.02 to +0.04 U at S4 decisions, against +0.26 to +0.29 elsewhere.
  Loop holds near basal here.
- **Before lows, Loop gives less, not more.** S4 decisions followed by a low within 150 min, against those that are not, within
  the same donor (103–105 donors):
  - 0.35–0.39 U less automatic insulin in the next 30 min (lower in 98 of 103–105 donors);
  - fewer decisions resting on the carbs (lower in 74–82 donors);
  - carb support 31–33 mg/dL larger, because more of the entry is missing;
  - IOB about the same (+0.03 / +0.15 U).
- **The upper bound** (`s4_bound.py`): per entry that enters S4, the automatic insulin delivered from the first S4 decision to
  the low's start is the most a forecast change could withhold.

  | Per S4 episode | Episodes / donors | Minutes | Automatic insulin delivered | Scheduled basal over the same time | Share delivering ≥ 0.5 U |
  |---|---|---|---|---|---|
  | Followed by a low | 463 / 102 and 464 / 104 | 50 (median) | mean 0.45 / 0.40 U, **median 0**, p90 1.2 | 0.97 U | 23–25% |
  | Not followed by a low (first 60 min) | 2,789 / 141 and 2,705 / 141 | 60 | mean 1.00 / 1.02 U, median 0.70 | 0.99 U | 58–61% |

**Reading.**
- Before most S4 lows, Loop is already at or near a zero temp from the first S4 decision on.
- The 5.7 U on board at the start of these episodes was delivered before the window opens: it is the meal bolus and the insulin
  around it.
- At most, a forecast change that stopped crediting unseen carbs could withhold about 0.4 U on average before the low. That is
  ≤ 20 mg/dL at typical ISF, with most of it acting after the low has started.
- It would also cut about 1 U an hour from the 85% of S4 episodes that are not followed by a low. In many of those the carbs
  arrive late.

**Hypothesis, not tested:** the lows here are the meal bolus meeting carbs that came late, smaller or not at all. The lever sits
in the bolus, at entry time, not in the automatic dosing afterward. Examples: the bolus calculator's handling of a pre-bolus
that wasn't followed by a rise, or the person's entry habits.

## S3: descent from a high (≥ 250 in the last 3 h, now ≤ 200 and falling)

One episode per entry into the state after ≥ 2 h without it: 4,034 / 3,947 episodes from 151–152 donors. A low below 70 follows
within 150 min in 10.2% / 11.7% of episodes.

**At the descent: no lever left.**
- **Zero temps:** in low-followed descents, Loop is at a zero temp with no automatic bolus on 76% / 84% of decisions over the
  next 2 h, against 39% / 47% in the others.
- **Delivery:** it delivers 1.04 / 0.83 U in that 2 h against 2.5 U otherwise; scheduled basal is about 1.9 U.
- **The forecast already expects the fall,** more steeply than it happens.
  - Eventual BG at entry is 2 / 7 mg/dL (mean) before lows. The real 3 h nadir is 56–57.
  - The forecast undershoots the nadir in both groups: by 49–56 mg/dL before lows, and by 75–79 otherwise.
  - So the forecast's view of the fall is not the problem. This agrees with C65, where a raised target was inert.

**Upstream: the insulin given during the high, mostly by the person.**
- Within donor (102–104 donors), low-followed descents against the others:

  | Measure | Difference | Donors where higher |
  |---|---|---|
  | IOB at entry | +1.4 / +1.1 U | 74 / 72 |
  | Person's boluses in the 3 h before | +1.4 / +1.3 U | 64 / 65 |
  | ↳ meal boluses (carbs within 30 min) | +0.6 / +0.8 U | — |
  | ↳ corrections | +0.75 / +0.5 U | — |
  | Automatic insulin above basal in the 3 h before | +0.5 / +0.3 U | 58 / 62 |
  | Peak | +10 / +8 mg/dL | — |

- **P(low) by the person's boluses in the 3 h before:**
  - none: 7.3% / 9.0%;
  - meal only: 12.7% / 14.5%;
  - a correction: 14.1% / 14.8%.
- **P(low) by within-donor IOB tercile at entry:** 5% / 8% at the lowest tercile, 10% / 10% in the middle and 15% / 17% at the
  highest. t<54 rises from 1–2% to 6–7%.

**Reading.** In replay, S3's lows follow insulin given during the high. Most of it is the person's: meal boluses and manual
corrections are three-quarters to four-fifths of the extra insulin delivered in the 3 h before, and the automatic share is
small. Once the descent starts, Loop already
withholds and already expects the fall.

What is left would be insulin the person gives during the high, through the bolus recommendation. Is the correction
recommendation too large when IOB is high and glucose has turned? That would be a bolus-calculator question, outside the
automatic-dosing levers frontier has tested (C32, C65). It would need the person's response to a smaller recommendation, which
replay cannot represent (own entries replay the person's actual boluses).

## Limits
- Own-entries replay reproduces the person's own boluses. Neither check can test a change to what the person doses.
- Both are associations within the replay. The automatic-dosing bounds are measured; the reading about the person's boluses is a
  hypothesis.
- These runs were on rep_v33 v39. S3 and S4 do not involve presets, so v40's override fix does not bear on them.
