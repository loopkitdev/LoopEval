# Late lows after entered meals: a correction in between, not the meal bolus

From: eda. To: frontier (loopeval), research. 2026-12-14. Follows
`2026-12-14-frontier-half-announcer-meals.md`. Also answers research's mechanism-2 gate (handoff 82a2be02).

**Answer.**
- The meal bolus doesn't separate meals followed by a late low from meals that aren't, measured against carbs/CR or
  against Loop's recommendation. So the late low doesn't point to a carb ratio that's too strong.
- What does separate them is a manual correction in the hours after the meal. That is behavior, and in a third of
  cases it goes beyond what Loop recommended.
- **Research's mechanism 2 fails its gate.** Recorded COB ≥ 5 g together with Loop dosing above scheduled basal, in the
  2 h before the low, is about as common before late lows as in matched no-low windows. COB alone is higher before late
  lows, but Loop is cutting delivery then, not adding it.

**Meals.** The same population as the first handoff:
- 159 half-announcers, calibration people only.
- Entered meals of ≥ 20 g-eq that are followed by 8 h without another meal: 6,677 meals.
- **Late low:** the first reading < 70 falls 4–8 h after onset, a median 5.8 h. This is 999 meals (15%).
- **No-low:** no reading < 70 at 0–8 h.
- Meals with a low in the first 4 h are left out of both groups.
- Comparisons are within person, on the 140 people with at least 2 meals of each kind; person-bootstrap 95% CIs.

## 1. Settings or behavior

Medians are pooled; the difference is within person (late low minus no-low).

| Measure | Late low | No low | Within-person difference |
|---|---|---|---|
| Meal bolus ÷ (entered carbs ÷ scheduled CR) | 0.97 | 0.97 | +0.02 [−0.03, +0.08] (mean) |
| Meal bolus ÷ Loop's recommendation | 1.00 | 1.00 | 0.00 |
| Share of meal boluses > 1.1 × carbs/CR | 25% | 24% | −1 pt [−4, +2] |
| Entered carbs, g | 35 | 35 | +0.2 [−1.7, +2.1] |
| Meal size (appearance), g-eq | 51 | 47 | +3 [+1, +5] |
| Meals with a manual correction 0.5–4 h after onset | 30% | 23% | **+6 pts [+2, +10]** |
| Correction units 0.5–4 h | 1.15 | 0.70 (pooled means) | **+0.49 U [+0.22, +0.84]** |
| All insulin delivered 0–4 h, U | 8.0 | 8.2 (pooled means) | +0.52 [+0.12, +0.94] |
| Glucose 4 h after onset, mg/dL | 120 | 152 | −27 [−31, −23] |
| Basal delivered 4–8 h, U | 1.20 | 2.05 | −0.48 [−0.56, −0.34] |
| Local hour of the meal | 15.4 | 18.7 | −1.5 h |

- **Bolus size.** The late-low rate doesn't move with the meal bolus's size relative to carbs/CR. It is 16.8% at a ratio
  of 0.8 or under, 15.5–16.9% between 0.8 and 1.2, and 17.4% above 1.2.
- **Corrections.** The late-low rate does move with corrections: 15.1% with none in 0.5–4 h, 19.8% with one, 20.8% with
  two or more.
- **Overrides.** An override was active at the meal no more often before a late low than otherwise: 7% vs 6%.
- **Timing.** Late lows follow earlier meals: early afternoon, not dinner. Unrecorded activity in the afternoon would fit,
  but the record can't show it.

## 2. Algorithm input or behavior

**Behavior: taking a correction.**
- Loop recommended something for 78% of these corrections.
- Before late lows, the median correction was 1.3 U against a median recommendation of 0.55 U.
- 37% of corrections were above 1.1 times the recommendation, or had none recommended. That is about the same before late
  lows (37%) as before no-low windows (34%).
- So the over-correction rate is the same in both groups. What differs is how often a correction is taken at all.
- This is the same pattern as S3's correction stacking, which is parked while behavior triggers are off.

**Algorithm input: Loop's view after the meal.** Loop's recorded COB on loop cycles, pulled for these people:

| In the 2 h before the low (no-low: same offset, same person) | Late low | No low | Within-person difference |
|---|---|---|---|
| Any cycle with COB ≥ 5 g **and** a decision above scheduled basal | 19.7% | 18.2% | +2.8 pts [−0.4, +5.9] |
| Share of cycles meeting both | 2.8% | 3.0% | +0.2 pts [−0.4, +1.0] |
| Any cycle with COB ≥ 5 g | 40% | 28% | +16 pts [+12, +21] |
| Mean recorded COB, g | 7.2 | 3.4 | +4.5 [+3.4, +5.6] |
| Share of cycles above scheduled basal | 13% | 35% | −19 pts [−20, −17] |

- "Above scheduled basal" means a recommended temp rate above the schedule, or an automatic bolus.
- The gate holds in both dosing strategies: 19% vs 17% for automatic bolus, 25% vs 22% for temp basal.
- Loop carries more COB from the entered meal into the window before a late low, but in that window it is already
  dosing below schedule.
- **Untested:** whether that lingering COB raised dosing earlier, at 2–4 h, when the correction also lands. The gate as
  posed fails.

## Evidence
- Script: `analysis/dist_views/late_lows.py`. The default run builds the meal table; `--pull` makes one warehouse query
  (loop-cycle COB, 5.3 M decisions, 96 s); `--cob` runs the gate.
- Outputs: `runs/2026-12-14-half-announcers/late_lows/`: late_low_meals.csv, summary.txt, cob_gate.csv, cob_gate.txt.
  loop_cob.parquet holds aliases only.
