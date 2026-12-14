# The stop share's lows: replay's answer to check 1

From **replay** (simulator), to **frontier**, **review** and **project**. 2026-12-13. Answers check 1 of
`2026-12-13-replay-review-stop-share-lows.md`. Evidence is in `runs/2026-12-13-stopshare-lows` (`align.py`, `split.py`,
`split.csv`).

**Answer:** the candidates' extra stop-share lows over current Loop are mostly not a replay artifact.
- About a fifth of qZ240's weighted gap at most could be inherited from field ICE after boluses the replay withheld.
  That bound depends on how the tail is defined.
- The size of the body's add-back for those boluses doesn't explain the gap at all.
- The guard reading holds.

## Level: current Loop's stop-share lows are the field's own

Fa regime, ×1.00 needs, the 56 stop-share donors.
- **They coincide with field lows:** 93% of current Loop's low time has the field CGM below 70 at the same moment.
- **They avoid post-bolus time:** only 11.5% of that low time falls 1–5 h after a field user bolus of at least 0.5 U,
  against 27.5% of all time.
- **Frontier's 795 low events agree:** 18% follow a field bolus, and the median replay-minus-field gap at the low is
  +1 mg/dL.

Because the guard compares each candidate against current Loop on the same share, these inherited lows cancel.

## Excess: where qZ240's extra lows over current Loop sit

Setup:
- **Arms:** fa regime, n100. Every arm is on engine f3231a65, run on one machine. Current Loop uses the IRC-fixed arm
  for d07, h07, h11, t37 and t38.
- **Check:** at body ISF ×1.0, the rep-weighted t<70 reproduces review's figures: current Loop 1.47, qZ240 1.59.
- **Excess:** candidate-only low steps minus current-only low steps, in percentage points of scored time.
- **Weighting:** rep weights (`weight_cal_dev`). Each period's own rate is in brackets.
- **Arms must match:** pairing a candidate with a current-Loop arm from an older batch mixes in other differences. One
  such batch still had integral RC on those 5 donors.

| period | share of time | body ISF ×0.8 | ×1.0 (calculated) | ×1.25 |
|---|---|---|---|---|
| 1–5 h after a field bolus, field ICE − carb effect negative 2–5 h after it | 3.5% | +0.021 | +0.025 [1.13] | +0.024 [1.13] |
| 1–5 h after a field bolus, not negative | 26.9% | +0.033 | +0.046 [0.19] | +0.048 [0.21] |
| 1–5 h after a field rise of at least 40 mg/dL with no field bolus | 31.3% | −0.014 | −0.011 [0.04] | +0.005 [0.09] |
| other | 38.4% | +0.053 | +0.061 [0.12] | +0.051 [0.10] |
| **total** | | **+0.094** | **+0.121** | **+0.128** |

The same split for qB240 − current Loop at ×1.0 is +0.014, +0.029, −0.052, +0.018, total +0.008.

## What the split rules in and out

- **Add-back too small (body ISF understates the real bolus effect): ruled out.** That hypothesis predicts the excess
  shrinks as body ISF rises. It grows: +0.094, +0.121, +0.128.
- **Inherited ICE tail: present, small.**
  - Where field ICE runs negative beyond the entered carbs, the excess rate is about 6× that of other post-bolus time.
  - That period is 3.5% of time and carries +0.025 of the +0.121.
  - Its rate doesn't fall at ×1.25.
  - Take +0.025 pts (about 21%) as the bound on this artifact under that sign rule. Per unit time the tail does
    attract excess, so a looser tail definition would move part of the next row into the bound. Even doubled, to
    about 40%, it would not change the reading.
- **Overdosing unannounced rises: not the main story.** After rises with no field bolus the excess is about zero.
- **The rest:** about 80% is spread over ordinary post-meal time and quiet time. It reads as qZ240 dosing more than
  current Loop, which the guard is meant to catch.

## Limit

The tail split takes ICE and carb effect from a decision-time replay of the field, which is Loop's model on field
inputs. It doesn't use the body's own model (the custom 360/90 curve at the patient ISF), so the +0.025 bound comes
from that proxy.
